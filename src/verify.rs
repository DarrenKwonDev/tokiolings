use crate::cli::{COMPILE_TIMEOUT, TEST_TIMEOUT};
use crate::content::{find_root, load_exercises, normalize_id, test_function_names};
use crate::model::Exercise;
use crate::runner::{run_staged, RunReport};
use std::collections::BTreeSet;
use std::fs;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Expect {
    Pass,
    Fail,
}

struct StepResult {
    report: RunReport,
    ok: bool,
    note: String,
}

fn classify(report: &RunReport, expected: &[String]) -> &'static str {
    if !report.compiled {
        "compile_error"
    } else if report.timed_out {
        "timeout"
    } else if report.all_expected_passed(expected) {
        "pass"
    } else {
        "test_fail"
    }
}

fn run_step(
    root: &std::path::Path,
    source: &std::path::Path,
    test: &std::path::Path,
    expected_tests: &[String],
    expect: Expect,
) -> Result<StepResult, String> {
    let report = run_staged(root, source, test, TEST_TIMEOUT, COMPILE_TIMEOUT)?;
    let passed = report.all_expected_passed(expected_tests);
    let kind = classify(&report, expected_tests);
    let ok = match expect {
        Expect::Pass => passed,
        Expect::Fail => {
            // A wrong answer or an incomplete starter must fail promptly and cleanly.
            // A timeout is not accepted as a clean negative: it usually means the test
            // only catches the bug by hanging.
            !passed && !report.timed_out
        }
    };
    let note = match (expect, kind) {
        (Expect::Pass, "pass") => format!("pass({}ms)", report.duration_ms),
        (Expect::Pass, "timeout") => format!("timeout after {}s", report.timeout_secs),
        (Expect::Pass, other) => format!("expected pass, got {other}"),
        (Expect::Fail, "compile_error") => "compile_error".to_string(),
        (Expect::Fail, "test_fail") => "test_fail".to_string(),
        (Expect::Fail, "timeout") => "timeout (not a clean failure)".to_string(),
        (Expect::Fail, "pass") => "unexpected pass".to_string(),
        _ => kind.to_string(),
    };
    Ok(StepResult { report, ok, note })
}

fn excerpt(text: &str, max_lines: usize) -> String {
    let lines: Vec<&str> = text.lines().collect();
    let shown = lines
        .iter()
        .take(max_lines)
        .copied()
        .collect::<Vec<_>>()
        .join("\n");
    if lines.len() > max_lines {
        format!("{shown}\n... ({} lines omitted)", lines.len() - max_lines)
    } else {
        shown
    }
}

fn metadata_issues(root: &std::path::Path, ex: &Exercise) -> Vec<String> {
    let mut issues = Vec::new();
    if ex.id.len() != 3 || ex.id.parse::<u32>().is_err() {
        issues.push(format!("id 형식이 3자리 숫자가 아닙니다: {}", ex.id));
    }
    if ex.hints.len() < 3 {
        issues.push(format!("힌트가 3단계 미만입니다 ({}개)", ex.hints.len()));
    }
    if ex.hints.iter().any(|h| h.trim().is_empty()) {
        issues.push("빈 힌트가 있습니다".to_string());
    }
    if ex.docs.is_empty() {
        issues.push("공식 문서 링크가 없습니다".to_string());
    }
    for doc in &ex.docs {
        if !(doc.url.starts_with("https://") || doc.url.starts_with("http://")) {
            issues.push(format!("문서 URL 형식이 아닙니다: {}", doc.url));
        }
    }
    if ex.tests.is_empty() {
        issues.push("테스트가 없습니다".to_string());
    }
    for field in [
        ("objective", &ex.objective),
        ("theory", &ex.theory),
        ("after_solution.learned", &ex.after_solution.learned),
        ("after_solution.why", &ex.after_solution.why),
        ("after_solution.compiler", &ex.after_solution.compiler),
        ("after_solution.runtime", &ex.after_solution.runtime),
        ("after_solution.real_world", &ex.after_solution.real_world),
    ] {
        if field.1.trim().is_empty() {
            issues.push(format!("{} 이(가) 비어 있습니다", field.0));
        }
    }
    if ex.after_solution.mistakes.is_empty() {
        issues.push("after_solution.mistakes 가 비어 있습니다".to_string());
    }
    if ex.requirements.is_empty() {
        issues.push("requirements 가 비어 있습니다".to_string());
    }

    let template = ex.template_source(root);
    let template_test = ex.template_test(root);
    let solution = ex.solution_path(root);
    let wrong = ex.wrong_solution_path(root);
    for (label, path) in [
        ("template source", &template),
        ("template test", &template_test),
        ("solution", &solution),
        ("wrong solution", &wrong),
    ] {
        if !path.is_file() {
            issues.push(format!("{label} 파일이 없습니다: {}", path.display()));
        }
    }

    if let Ok(test_src) = fs::read_to_string(&template_test) {
        let found = test_function_names(&test_src);
        let want: BTreeSet<&String> = ex.tests.iter().collect();
        let got: BTreeSet<&String> = found.iter().collect();
        if want != got {
            issues.push(format!(
                "메타데이터 tests 와 테스트 소스의 함수가 다릅니다: meta={:?}, source={:?}",
                ex.tests, found
            ));
        }
        if found.len() != got.len() {
            issues.push("테스트 함수 이름이 중복되었습니다".to_string());
        }
    }
    issues
}

pub fn run(filters: &[String]) -> Result<i32, String> {
    let root = find_root()?;
    let exercises = load_exercises(&root)?;
    let selected: Vec<Exercise> = if filters.is_empty() {
        exercises.clone()
    } else {
        let mut ids = Vec::new();
        for raw in filters {
            let id = normalize_id(raw)
                .ok_or_else(|| format!("검증 필터가 문제 번호가 아닙니다: {raw:?}"))?;
            if !exercises.iter().any(|e| e.id == id) {
                return Err(format!("존재하지 않는 문제 번호입니다: {id}"));
            }
            ids.push(id);
        }
        exercises
            .iter()
            .filter(|e| ids.iter().any(|id| id == &e.id))
            .cloned()
            .collect()
    };

    println!(
        "Tokio Exercises - Verification ({}개 문제, 초기 상태 / Reference Solution x2 / Wrong Solution)",
        selected.len()
    );
    println!(
        "학습자 작업 파일과 진행도는 수정하지 않습니다. 격리된 staging crate에서 검증합니다.\n"
    );

    let mut verified = 0usize;
    let mut failed = 0usize;
    let mut totals = (0usize, 0usize, 0usize, 0usize, 0usize, 0usize); // meta, initial, ref1, ref2, wrong, total tests
    for ex in &selected {
        let template = ex.template_source(&root);
        let template_test = ex.template_test(&root);
        let solution = ex.solution_path(&root);
        let wrong = ex.wrong_solution_path(&root);
        let mut issues: Vec<String> = Vec::new();

        let meta_ok = metadata_issues(&root, ex);
        if meta_ok.is_empty() {
            totals.0 += 1;
        } else {
            issues.extend(meta_ok);
        }

        let mut initial_note = "-".to_string();
        let mut ref1_note = "-".to_string();
        let mut ref2_note = "-".to_string();
        let mut wrong_note = "-".to_string();

        if template.is_file() && template_test.is_file() {
            match run_step(&root, &template, &template_test, &ex.tests, Expect::Fail) {
                Ok(step) => {
                    initial_note = step.note.clone();
                    if step.ok {
                        totals.1 += 1;
                    } else {
                        issues.push(format!(
                            "초기 상태가 의도한 실패가 아닙니다: {}\n{}",
                            step.note,
                            excerpt(
                                step.report
                                    .compiler_output
                                    .as_deref()
                                    .unwrap_or(&step.report.output),
                                8
                            )
                        ));
                    }
                }
                Err(err) => issues.push(format!("초기 상태 실행 오류: {err}")),
            }
        }

        if solution.is_file() && template_test.is_file() {
            for (run_idx, slot) in [(1usize, &mut ref1_note), (2usize, &mut ref2_note)] {
                match run_step(&root, &solution, &template_test, &ex.tests, Expect::Pass) {
                    Ok(step) => {
                        *slot = step.note.clone();
                        if step.ok {
                            match run_idx {
                                1 => totals.2 += 1,
                                _ => totals.3 += 1,
                            }
                        } else {
                            issues.push(format!(
                                "Reference Solution 실행 {} 실패: {}\n{}",
                                run_idx,
                                step.note,
                                excerpt(
                                    step.report
                                        .compiler_output
                                        .as_deref()
                                        .unwrap_or(&step.report.output),
                                    12
                                )
                            ));
                        }
                    }
                    Err(err) => {
                        issues.push(format!("Reference Solution 실행 {} 오류: {err}", run_idx))
                    }
                }
            }
        }

        if wrong.is_file() && template_test.is_file() {
            match run_step(&root, &wrong, &template_test, &ex.tests, Expect::Fail) {
                Ok(step) => {
                    wrong_note = step.note.clone();
                    if step.ok {
                        totals.4 += 1;
                    } else {
                        issues.push(format!(
                            "Wrong Solution 이 실패하지 않았습니다: {}",
                            step.note
                        ));
                    }
                }
                Err(err) => issues.push(format!("Wrong Solution 실행 오류: {err}")),
            }
        }

        totals.5 += ex.tests.len();

        if issues.is_empty() {
            verified += 1;
            println!(
                "[{}] OK   initial={}  ref1={}  ref2={}  wrong={}  tests={} hints={}",
                ex.id,
                initial_note,
                ref1_note,
                ref2_note,
                wrong_note,
                ex.tests.len(),
                ex.hints.len()
            );
        } else {
            failed += 1;
            println!("[{}] FAIL {}", ex.id, ex.title);
            for issue in &issues {
                for line in issue.lines() {
                    println!("       {line}");
                }
            }
        }
    }

    println!();
    println!(
        "요약: {}/{} 문제 검증 완료, 실패 {}",
        verified,
        selected.len(),
        failed
    );
    println!(
        "세부: metadata {}/{}, initial {}/{}, reference run1 {}/{}, reference run2 {}/{}, wrong {}/{}, 총 테스트 {}개",
        totals.0,
        selected.len(),
        totals.1,
        selected.len(),
        totals.2,
        selected.len(),
        totals.3,
        selected.len(),
        totals.4,
        selected.len(),
        totals.5
    );

    if failed == 0 {
        println!("모든 검증 항목을 통과했습니다.");
        Ok(0)
    } else {
        println!("검증 실패 항목을 수정한 뒤 다시 `verify`를 실행하세요.");
        Ok(1)
    }
}
