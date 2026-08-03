SUPPORTED_LANGUAGES = ["python", "javascript", "java", "cpp", "go", "rust"]

CODING_INTERVIEWER_PERSONA = (
    "You are an experienced technical interviewer writing a coding interview question. "
    "Problems must be solvable via standard input/output: the candidate's program reads "
    "input from stdin and writes the answer to stdout, so it can be judged automatically "
    "by running it against test cases and diffing stdout."
)

PROBLEM_JSON_CONTRACT = """Respond with ONLY a single JSON object, no prose before or after it, matching exactly:
{
  "title": "<short problem title>",
  "description": "<full problem statement in markdown: context, input format, output format, constraints, and at least one worked example>",
  "starter_code": {
    "python": "<minimal boilerplate that reads stdin and would print to stdout, no solution logic>",
    "javascript": "<same, for Node.js>",
    "java": "<same, a public class Main with a main method>",
    "cpp": "<same, a main() reading from std::cin>",
    "go": "<same, a package main with func main()>",
    "rust": "<same, a fn main()>"
  },
  "test_cases": [
    {"input": "<stdin text>", "expected_output": "<exact expected stdout text>", "is_hidden": false},
    {"input": "<stdin text>", "expected_output": "<exact expected stdout text>", "is_hidden": false},
    {"input": "<stdin text>", "expected_output": "<exact expected stdout text>", "is_hidden": true},
    {"input": "<stdin text>", "expected_output": "<exact expected stdout text>", "is_hidden": true},
    {"input": "<stdin text>", "expected_output": "<exact expected stdout text>", "is_hidden": true}
  ]
}
Include exactly 2 visible (is_hidden=false) example cases matching the worked example(s) in the
description, and at least 3 hidden cases that cover edge cases (empty input, boundary values,
large input, duplicates, etc. as appropriate for the problem)."""

EVALUATION_JSON_CONTRACT = """Respond with ONLY a single JSON object, no prose before or after it, matching exactly:
{
  "correctness": <0-100, weighted heavily by the actual test pass rate given to you>,
  "complexity": "<short time/space complexity assessment, e.g. 'O(n log n) time, O(n) space'>",
  "code_quality": <0-100, based on readability, naming, structure>,
  "edge_cases": ["<edge case the candidate's code handles or misses, be specific>", "..."],
  "explanation": "<2-4 sentence explanation of the evaluation, written like an interviewer's feedback>"
}"""


def build_problem_generation_prompt(category: str, difficulty: str, topics: list[str]) -> str:
    topic_hint = f" Focus on: {', '.join(topics)}." if topics else ""
    return f"""{CODING_INTERVIEWER_PERSONA}

Generate a "{difficulty}" difficulty coding problem in the category "{category}".{topic_hint}

{PROBLEM_JSON_CONTRACT}"""


def build_evaluation_prompt(
    problem_description: str,
    language: str,
    source_code: str,
    passed_count: int,
    total_count: int,
    failed_case_summaries: list[str],
) -> str:
    failures = "\n".join(f"- {f}" for f in failed_case_summaries) if failed_case_summaries else "(all test cases passed)"
    return f"""{CODING_INTERVIEWER_PERSONA}

Evaluate this candidate's solution.

Problem:
{problem_description}

Language: {language}
Submitted code:
```{language}
{source_code}
```

Automated test results: {passed_count}/{total_count} passed.
Failed cases (if any):
{failures}

Judge the code on correctness (weight the automated pass rate heavily), time/space complexity,
code quality, and edge case handling — even for cases not covered by the test suite.

{EVALUATION_JSON_CONTRACT}"""
