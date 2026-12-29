#!/usr/bin/env python3
"""Generate exercise crates, templates, solutions, wrong solutions, hints and metadata.

This is a maintainer tool. Learners normally never run it; it rewrites generated
files under exercises/, templates/, solutions/, wrong_solutions/ and lessons/.
Run from the project root:  python3 tools/build_content.py
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from packs import CHAPTERS, EXERCISES  # noqa: E402

GENERATED_DIRS = [
    "exercises",
    "templates",
    "solutions",
    "wrong_solutions",
    "lessons",
]


def toml_str(value: str) -> str:
    # JSON string escapes are valid TOML basic-string escapes.
    return json.dumps(value, ensure_ascii=False)


def toml_array(values) -> str:
    return "[" + ", ".join(toml_str(v) for v in values) + "]"


def module_header(spec: dict) -> str:
    lines = [
        f"//! Exercise {spec['id']} - {spec['title']}",
        "//!",
        "//! 학습 목표",
        f"//! {spec['objective']}",
        "//!",
        "//! 요구사항",
    ]
    for i, req in enumerate(spec["requirements"], 1):
        lines.append(f"//! {i}. {req}")
    if spec["constraints"]:
        lines += ["//!", "//! 제약 조건"]
        for c in spec["constraints"]:
            lines.append(f"//! - {c}")
    lines += ["", ""]
    return "\n".join(lines)


def cargo_toml(spec: dict) -> str:
    pkg = f"tokio-exercises-{spec['id']}"
    stem = f"{spec['id']}_{spec['slug']}"
    extra = "".join(f"{dep}.workspace = true\n" for dep in spec.get("deps", []))
    return f"""[package]
name = "{pkg}"
version.workspace = true
edition.workspace = true
rust-version.workspace = true
publish = false

[lib]
name = "exercise"
path = "src/lib.rs"

[[test]]
name = "grade"
path = "../../../templates/tests/{stem}.rs"

[dependencies]
tokio.workspace = true
tokio-util.workspace = true
bytes.workspace = true
{extra}"""


def meta_toml(chapter: dict, spec: dict) -> str:
    docs = spec.get("docs") or chapter["docs"]
    lines = [
        f"id = {toml_str(spec['id'])}",
        f"slug = {toml_str(spec['slug'])}",
        f"title = {toml_str(spec['title'])}",
        f"chapter = {toml_str(chapter['code'])}",
        f"chapter_title = {toml_str(chapter['title'])}",
        f"chapter_dir = {toml_str(chapter['dir'])}",
        f"difficulty = {toml_str(spec['difficulty'])}",
        f"kind = {toml_str(spec['kind'])}",
        f"time_minutes = {int(spec['time_minutes'])}",
        f"objective = {toml_str(spec['objective'])}",
        f"theory = {toml_str(spec['theory'])}",
        f"apis = {toml_array(spec['apis'])}",
        f"requirements = {toml_array(spec['requirements'])}",
        f"constraints = {toml_array(spec['constraints'])}",
        f"manual_review = {toml_array(spec.get('manual_review') or [])}",
        f"tests = {toml_array(spec['tests'])}",
        f"hints = {toml_array(spec['hints'])}",
        "",
        "[after_solution]",
        f"learned = {toml_str(spec['learned'])}",
        f"why = {toml_str(spec['why'])}",
        f"compiler = {toml_str(spec['compiler'])}",
        f"runtime = {toml_str(spec['runtime'])}",
        f"mistakes = {toml_array(spec['mistakes'])}",
        f"real_world = {toml_str(spec['real_world'])}",
        "",
    ]
    for doc in docs:
        lines += [
            "[[docs]]",
            f"title = {toml_str(doc[0])}",
            f"url = {toml_str(doc[1])}",
            "",
        ]
    return "\n".join(lines)


def lesson_markdown(chapter: dict, specs: list[dict]) -> str:
    lines = [
        f"# Chapter {chapter['code']}. {chapter['title']}",
        "",
        chapter["intro"].strip(),
        "",
        "## 학습 목표",
        "",
    ]
    for goal in chapter["goals"]:
        lines.append(f"- {goal}")
    lines += ["", "## 문제 목록", "", "| ID | 제목 | 난이도 | 유형 | 예상 시간 |", "|---|---|---|---|---|"]
    for s in specs:
        lines.append(
            f"| {s['id']} | {s['title']} | {s['difficulty']} | {s['kind']} | {s['time_minutes']}분 |"
        )
    if chapter.get("notes"):
        lines += ["", "## 참고", "", chapter["notes"].strip()]
    lines += ["", "## 공식 문서", ""]
    for title, url in chapter["docs"]:
        lines.append(f"- [{title}]({url})")
    lines.append("")
    return "\n".join(lines)


def curriculum_markdown(chapter_specs: dict) -> str:
    lines = [
        "# Tokio Exercises - Curriculum",
        "",
        f"총 {len(EXERCISES)}문제. 각 챕터는 앞 챕터의 개념을 전제로 하며, Chapters 13-14는 실시간 시세/트레이딩 시스템으로 앞의 내용을 조합한다.",
        "문제별 목표/요구사항/힌트/해설은 `exercises/`와 CLI(`cargo run`)에서 확인한다.",
        "",
        "| Chapter | 제목 | 문제 | 범위 | 난이도 흐름 |",
        "|---|---|---|---|---|",
    ]
    for chapter in CHAPTERS:
        specs = [s for s in EXERCISES if s["chapter"] == chapter["code"]]
        if not specs:
            continue
        ids = f"{specs[0]['id']}~{specs[-1]['id']} / {len(specs)}문제"
        flow = f"{specs[0]['difficulty']} → {specs[-1]['difficulty']}"
        if specs[0]["difficulty"] == specs[-1]["difficulty"]:
            flow = specs[0]["difficulty"]
        lines.append(f"| {chapter['code']} | {chapter['title']} | {ids} | {chapter['summary']} | {flow} |")
    lines += ["", "## 전체 문제 목록", ""]
    for chapter in CHAPTERS:
        specs = [s for s in EXERCISES if s["chapter"] == chapter["code"]]
        if not specs:
            continue
        lines += [f"### Chapter {chapter['code']}. {chapter['title']}", ""]
        for s in specs:
            lines.append(
                f"- **{s['id']} {s['title']}** — {s['kind']}, {s['difficulty']}, ~{s['time_minutes']}분"
            )
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    # ---- validation ----
    chapter_by_code = {c["code"]: c for c in CHAPTERS}
    ids = [s["id"] for s in EXERCISES]
    expected = [f"{i:03d}" for i in range(1, len(EXERCISES) + 1)]
    if ids != expected:
        missing = sorted(set(expected) - set(ids))
        extra = sorted(set(ids) - set(expected))
        dup = sorted({x for x in ids if ids.count(x) > 1})
        print(f"ID validation failed: missing={missing} extra={extra} dup={dup}", file=sys.stderr)
        return 1
    for spec in EXERCISES:
        if spec["chapter"] not in chapter_by_code:
            print(f"{spec['id']}: unknown chapter {spec['chapter']}", file=sys.stderr)
            return 1
        stem = f"{spec['id']}_{spec['slug']}"
        if not stem.replace("_", "").isalnum():
            print(f"{spec['id']}: slug must be ascii snake_case: {spec['slug']}", file=sys.stderr)
            return 1

    # ---- clean generated directories ----
    for name in GENERATED_DIRS:
        path = ROOT / name
        if path.exists():
            shutil.rmtree(path)
        path.mkdir(parents=True, exist_ok=True)
    (ROOT / "templates" / "tests").mkdir(parents=True, exist_ok=True)

    # ---- write files ----
    for spec in EXERCISES:
        chapter = chapter_by_code[spec["chapter"]]
        stem = f"{spec['id']}_{spec['slug']}"
        ex_dir = ROOT / "exercises" / chapter["dir"] / stem
        (ex_dir / "src").mkdir(parents=True, exist_ok=True)
        (ex_dir / "tests").mkdir(parents=True, exist_ok=True)

        stub_text = module_header(spec) + spec["stub"].strip() + "\n"
        solution_text = (
            f"// Reference solution for Exercise {spec['id']} - {spec['title']}\n"
            + spec["solution"].strip()
            + "\n"
        )
        wrong_text = (
            f"// Representative WRONG solution for Exercise {spec['id']} - {spec['title']}\n"
            "// This file exists only for grader verification; it must fail the tests.\n"
            + spec["wrong"].strip()
            + "\n"
        )
        test_text = (
            f"// Grading tests for Exercise {spec['id']} - {spec['title']}\n"
            "// Do not edit this file to make tests pass: grading uses the pristine copy\n"
            "// under templates/tests/. `reset` restores the display copy under tests/grade.rs.\n"
            + spec["test"].strip()
            + "\n"
        )

        (ex_dir / "Cargo.toml").write_text(cargo_toml(spec), encoding="utf-8")
        (ex_dir / "src" / "lib.rs").write_text(stub_text, encoding="utf-8")
        (ex_dir / "tests" / "grade.rs").write_text(test_text, encoding="utf-8")
        (ex_dir / "exercise.toml").write_text(meta_toml(chapter, spec), encoding="utf-8")

        (ROOT / "templates" / f"{stem}.rs").write_text(stub_text, encoding="utf-8")
        (ROOT / "templates" / "tests" / f"{stem}.rs").write_text(test_text, encoding="utf-8")
        (ROOT / "solutions" / f"{stem}.rs").write_text(solution_text, encoding="utf-8")
        (ROOT / "wrong_solutions" / f"{stem}.rs").write_text(wrong_text, encoding="utf-8")

    for chapter in CHAPTERS:
        specs = [s for s in EXERCISES if s["chapter"] == chapter["code"]]
        (ROOT / "lessons" / f"{chapter['dir']}.md").write_text(
            lesson_markdown(chapter, specs), encoding="utf-8"
        )

    (ROOT / "CURRICULUM.md").write_text(curriculum_markdown(chapter_by_code), encoding="utf-8")

    test_total = sum(len(s["tests"]) for s in EXERCISES)
    print(f"Generated {len(EXERCISES)} exercises, {test_total} grading tests, {len(CHAPTERS)} chapters.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
