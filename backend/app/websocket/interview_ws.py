import base64
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models.interview import Interview, Question
from app.schemas.interview import QuestionOut
from app.services import interview_engine
from app.services.llm_service import LLMServiceError
from app.services.stt_service import STTServiceError, transcribe_audio
from app.services.tts_service import TTSServiceError, synthesize_speech
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()

"""
Protocol (JSON control messages + raw binary audio frames on one socket):

Server -> Client:
  {"type": "question", "question": {...}, "audio_base64": "<wav b64 or null>"}
  {"type": "transcript", "text": "..."}                       # STT result of the candidate's last answer
  {"type": "evaluation", "evaluation": {...}, "reasoning": "..."}
  {"type": "completed", "interview_id": "..."}
  {"type": "error", "detail": "..."}

Client -> Server:
  <binary WAV/WebM audio blob>                                 # one full recording per turn (push-to-talk)
  {"type": "end"}                                               # end the interview early

Reuses app.services.interview_engine unchanged — voice only adds an STT step before
submit_answer and a TTS step after each generated question, so the REST endpoints
from Phase 1 keep working exactly as before for text-only clients.
"""


async def _send_question(ws: WebSocket, question: Question, msg_type: str = "question") -> None:
    audio_b64 = None
    try:
        audio_bytes = await synthesize_speech(question.text)
        audio_b64 = base64.b64encode(audio_bytes).decode("ascii")
    except TTSServiceError as exc:
        logger.warning("TTS unavailable, sending text-only question: %s", exc)

    await ws.send_json(
        {
            "type": msg_type,
            "question": QuestionOut.model_validate(question).model_dump(),
            "audio_base64": audio_b64,
        }
    )


@router.websocket("/ws/ai-interview/{interview_id}")
async def interview_socket(ws: WebSocket, interview_id: str) -> None:
    await ws.accept()
    db: Session = SessionLocal()
    try:
        interview = db.get(Interview, interview_id)
        if interview is None:
            await ws.send_json({"type": "error", "detail": f"Interview {interview_id} not found"})
            await ws.close(code=4404)
            return
        if interview.status != "in_progress":
            await ws.send_json({"type": "error", "detail": "Interview is not in progress"})
            await ws.close(code=4400)
            return

        current_question = max(interview.questions, key=lambda q: q.order_index)
        await _send_question(ws, current_question, msg_type="question")

        while True:
            message = await ws.receive()
            if message.get("type") == "websocket.disconnect":
                break

            text_payload = message.get("text")
            if text_payload is not None:
                try:
                    control = json.loads(text_payload)
                except json.JSONDecodeError:
                    continue
                if control.get("type") == "end":
                    interview = await interview_engine.end_interview(db, interview_id)
                    await ws.send_json({"type": "completed", "interview_id": interview.id})
                    break
                continue

            audio_bytes = message.get("bytes")
            if not audio_bytes:
                continue

            try:
                transcript = await transcribe_audio(audio_bytes)
            except STTServiceError as exc:
                await ws.send_json({"type": "error", "detail": str(exc)})
                continue

            answer_text = transcript["text"].strip()
            if not answer_text:
                await ws.send_json(
                    {"type": "error", "detail": "Could not detect speech in that recording — please try again."}
                )
                continue

            await ws.send_json({"type": "transcript", "text": answer_text})

            try:
                result = await interview_engine.submit_answer(db, interview_id, current_question.id, answer_text)
            except interview_engine.InterviewEngineError as exc:
                await ws.send_json({"type": "error", "detail": str(exc)})
                continue
            except LLMServiceError as exc:
                await ws.send_json({"type": "error", "detail": str(exc)})
                continue

            answer = result["answer"]
            interview = result["interview"]
            next_question = result["next_question"]

            scores = {k: v for k, v in answer.scores.items() if k != "_topic"}
            await ws.send_json({"type": "evaluation", "evaluation": scores, "reasoning": answer.reasoning})

            if next_question is None:
                await ws.send_json({"type": "completed", "interview_id": interview.id})
                break

            current_question = next_question
            await _send_question(ws, current_question, msg_type="question")

    except WebSocketDisconnect:
        logger.info("Client disconnected from interview %s", interview_id)
    finally:
        db.close()
