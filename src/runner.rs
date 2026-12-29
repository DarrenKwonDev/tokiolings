use crate::model::{Exercise, OutputBlock, TestRecord};
use serde_json::Value;
use std::fs::{self, File};
use std::io::Read;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::{Duration, Instant};

static TEMP_COUNTER: AtomicU64 = AtomicU64::new(0);

#[derive(Debug, Clone)]
pub struct TestOutcome {
    pub name: String,
    pub passed: bool,
}

#[derive(Debug, Clone)]
pub struct RunReport {
    pub compiled: bool,
    pub timed_out: bool,
    pub exit_success: bool,
    pub tests: Vec<TestOutcome>,
    pub output: String,
    pub compiler_output: Option<String>,
    pub duration_ms: u128,
    pub timeout_secs: u64,
}

impl RunReport {
    pub fn all_expected_passed(&self, expected: &[String]) -> bool {
        if !self.compiled || self.timed_out || !self.exit_success {
            return false;
        }
        expected.iter().all(|name| {
            self.tests
                .iter()
                .any(|outcome| outcome.name == *name && outcome.passed)
        })
    }

    /// Records for the expected tests, preserving metadata order.
    pub fn records(&self, expected: &[String]) -> Vec<TestRecord> {
        expected
            .iter()
            .map(|name| {
                let passed = self
                    .tests
                    .iter()
                    .any(|outcome| outcome.name == *name && outcome.passed);
                TestRecord {
                    name: name.clone(),
                    passed,
                }
            })
            .collect()
    }

    pub fn outcome_label(&self, passed: bool) -> &'static str {
        if !self.compiled {
            "compile_error"
        } else if self.timed_out {
            "timeout"
        } else if passed {
            "passed"
        } else {
            "failed"
        }
    }
}

#[derive(Debug)]
struct CommandResult {
    success: bool,
    timed_out: bool,
    stdout: String,
    stderr: String,
    duration_ms: u128,
}

fn tmp_dir(root: &Path) -> PathBuf {
    let dir = root.join(".tokio-exercises/tmp");
    let _ = fs::create_dir_all(&dir);
    dir
}

fn unique_tmp(root: &Path, tag: &str) -> PathBuf {
    let n = TEMP_COUNTER.fetch_add(1, Ordering::SeqCst);
    tmp_dir(root).join(format!("{}-{}-{}.log", std::process::id(), tag, n))
}

fn read_and_remove(path: &Path) -> String {
    let mut buf = Vec::new();
    if let Ok(mut f) = File::open(path) {
        let _ = f.read_to_end(&mut buf);
    }
    let _ = fs::remove_file(path);
    String::from_utf8_lossy(&buf).into_owned()
}

#[cfg(unix)]
fn kill_group(pid: u32) {
    // Every child is started as the leader of its own process group, so this also
    // reaps any helper processes it spawned.
    unsafe {
        libc::kill(-(pid as i32), libc::SIGKILL);
    }
}

#[cfg(not(unix))]
fn kill_group(_pid: u32) {}

/// Run a command with stdout/stderr redirected to files and a hard wall-clock limit.
/// The child gets its own process group; on timeout the entire group is killed.
fn run_command_with_timeout(
    program: &str,
    args: &[String],
    cwd: &Path,
    envs: &[(&str, &str)],
    timeout: Duration,
    root_for_tmp: &Path,
) -> Result<CommandResult, String> {
    let out_path = unique_tmp(root_for_tmp, "out");
    let err_path = unique_tmp(root_for_tmp, "err");
    let out_file = File::create(&out_path).map_err(|e| format!("임시 파일 생성 실패: {e}"))?;
    let err_file = File::create(&err_path).map_err(|e| format!("임시 파일 생성 실패: {e}"))?;

    let mut cmd = Command::new(program);
    cmd.args(args)
        .current_dir(cwd)
        .stdin(Stdio::null())
        .stdout(Stdio::from(out_file))
        .stderr(Stdio::from(err_file));
    for (k, v) in envs {
        cmd.env(k, v);
    }
    #[cfg(unix)]
    {
        use std::os::unix::process::CommandExt;
        cmd.process_group(0);
    }

    let start = Instant::now();
    let mut child = match cmd.spawn() {
        Ok(child) => child,
        Err(err) => {
            let _ = fs::remove_file(&out_path);
            let _ = fs::remove_file(&err_path);
            return Err(format!("{program} 실행 실패: {err}"));
        }
    };
    let pid = child.id();

    let (status, timed_out) = loop {
        match child.try_wait() {
            Ok(Some(status)) => break (Some(status), false),
            Ok(None) => {
                if start.elapsed() >= timeout {
                    kill_group(pid);
                    let _ = child.kill();
                    let status = child.wait().ok();
                    break (status, true);
                }
                std::thread::sleep(Duration::from_millis(15));
            }
            Err(err) => {
                let _ = child.kill();
                let _ = child.wait();
                let _ = fs::remove_file(&out_path);
                let _ = fs::remove_file(&err_path);
                return Err(format!("프로세스 상태 확인 실패: {err}"));
            }
        }
    };

    let duration_ms = start.elapsed().as_millis();
    let stdout = read_and_remove(&out_path);
    let stderr = read_and_remove(&err_path);
    Ok(CommandResult {
        success: !timed_out && status.map(|s| s.success()).unwrap_or(false),
        timed_out,
        stdout,
        stderr,
        duration_ms,
    })
}

fn cargo_envs() -> Vec<(&'static str, &'static str)> {
    vec![
        ("CARGO_TERM_COLOR", "never"),
        ("RUST_BACKTRACE", "0"),
        ("NO_COLOR", "1"),
    ]
}

fn parse_grade_output(stdout: &str) -> Vec<TestOutcome> {
    let mut outcomes = Vec::new();
    for line in stdout.lines() {
        let trimmed = line.trim();
        let Some(rest) = trimmed.strip_prefix("test ") else {
            continue;
        };
        let Some((name, status)) = rest.rsplit_once(" ... ") else {
            continue;
        };
        if name.starts_with("result:") {
            continue;
        }
        let status = status.trim();
        if status.starts_with("ok") {
            outcomes.push(TestOutcome {
                name: name.trim().to_string(),
                passed: true,
            });
        } else if status.starts_with("FAILED") {
            outcomes.push(TestOutcome {
                name: name.trim().to_string(),
                passed: false,
            });
        }
    }
    outcomes
}

fn compile_grade(
    root: &Path,
    manifest_dir: &Path,
    package_args: &[&str],
    target_dir: Option<&Path>,
    timeout: Duration,
) -> Result<Result<PathBuf, String>, String> {
    let mut args: Vec<String> = vec!["test".into(), "--no-run".into()];
    for a in package_args {
        args.push((*a).to_string());
    }
    args.push("--message-format=json".into());

    // No --locked here: staging crates have their own lockfile. For workspace packages
    // the project lockfile is already present and cargo keeps it stable.
    let mut envs = cargo_envs();
    let target_string;
    if let Some(target) = target_dir {
        target_string = target.to_string_lossy().into_owned();
        envs.push(("CARGO_TARGET_DIR", target_string.as_str()));
    }

    let result = run_command_with_timeout("cargo", &args, manifest_dir, &envs, timeout, root)?;
    let mut rendered = String::new();
    let mut executable: Option<PathBuf> = None;
    for line in result.stdout.lines() {
        let Ok(value) = serde_json::from_str::<Value>(line) else {
            continue;
        };
        match value.get("reason").and_then(Value::as_str) {
            Some("compiler-message") => {
                if let Some(text) = value
                    .get("message")
                    .and_then(|m| m.get("rendered"))
                    .and_then(Value::as_str)
                {
                    if !text.trim().is_empty() {
                        rendered.push_str(text);
                        if !rendered.ends_with('\n') {
                            rendered.push('\n');
                        }
                    }
                }
            }
            Some("compiler-artifact") => {
                let is_grade = value
                    .get("target")
                    .and_then(|t| t.get("name"))
                    .and_then(Value::as_str)
                    == Some("grade");
                let is_test = value
                    .get("profile")
                    .and_then(|p| p.get("test"))
                    .and_then(Value::as_bool)
                    == Some(true);
                if is_grade && is_test {
                    if let Some(exe) = value.get("executable").and_then(Value::as_str) {
                        executable = Some(PathBuf::from(exe));
                    }
                }
            }
            _ => {}
        }
    }

    if result.timed_out {
        let mut msg = format!(
            "컴파일이 {}초 안에 끝나지 않아 중단했습니다.\n",
            timeout.as_secs()
        );
        msg.push_str(&rendered);
        msg.push_str(&result.stderr);
        return Ok(Err(msg));
    }

    match (result.success, executable) {
        (true, Some(exe)) if exe.is_file() => Ok(Ok(exe)),
        (true, _) => Ok(Err(format!(
            "테스트 실행 파일을 찾지 못했습니다.\n{}\n{}",
            rendered, result.stderr
        ))),
        (false, _) => {
            let mut msg = String::new();
            if rendered.trim().is_empty() {
                msg.push_str(&result.stderr);
                msg.push_str(&result.stdout);
            } else {
                msg.push_str(&rendered);
                let extra: Vec<&str> = result
                    .stderr
                    .lines()
                    .filter(|l| {
                        l.trim_start().starts_with("error") || l.contains("could not compile")
                    })
                    .collect();
                if !extra.is_empty() {
                    msg.push_str("\n--- cargo ---\n");
                    msg.push_str(&extra.join("\n"));
                    msg.push('\n');
                }
            }
            Ok(Err(msg.trim_end().to_string()))
        }
    }
}

fn run_test_binary(
    root: &Path,
    executable: &Path,
    cwd: &Path,
    nocapture: bool,
    timeout: Duration,
) -> Result<CommandResult, String> {
    let mut args = vec!["--test-threads=1".to_string()];
    if nocapture {
        args.push("--nocapture".to_string());
    }
    args.push("--color=never".to_string());
    let envs = vec![("RUST_BACKTRACE", "0"), ("NO_COLOR", "1")];
    run_command_with_timeout(
        &executable.to_string_lossy(),
        &args,
        cwd,
        &envs,
        timeout,
        root,
    )
}

fn build_report(
    compiled: bool,
    compiler_output: Option<String>,
    cmd: Option<CommandResult>,
    timeout: Duration,
) -> RunReport {
    let timeout_secs = timeout.as_secs();
    match cmd {
        None => RunReport {
            compiled: false,
            timed_out: false,
            exit_success: false,
            tests: Vec::new(),
            output: compiler_output.clone().unwrap_or_default(),
            compiler_output,
            duration_ms: 0,
            timeout_secs,
        },
        Some(cmd) => {
            let tests = parse_grade_output(&cmd.stdout);
            let mut combined = cmd.stdout.clone();
            if !cmd.stderr.trim().is_empty() {
                if !combined.is_empty() && !combined.ends_with('\n') {
                    combined.push('\n');
                }
                combined.push_str(&cmd.stderr);
            }
            if cmd.timed_out {
                combined.push_str(&format!(
                    "\n[runner] 테스트 프로세스가 {}초 제한을 초과하여 종료되었습니다. 무한 루프, 데드락, 또는 끝나지 않는 await를 확인하세요.\n",
                    timeout.as_secs()
                ));
            }
            RunReport {
                compiled,
                timed_out: cmd.timed_out,
                exit_success: cmd.success,
                tests,
                output: combined,
                compiler_output: None,
                duration_ms: cmd.duration_ms,
                timeout_secs,
            }
        }
    }
}

/// Compile and run a workspace exercise. `nocapture` is used by the `run` command.
pub fn run_workspace_exercise(
    root: &Path,
    ex: &Exercise,
    nocapture: bool,
    timeout: Duration,
    compile_timeout: Duration,
) -> Result<RunReport, String> {
    let pkg = ex.package();
    let compile = compile_grade(root, root, &["-p", pkg.as_str()], None, compile_timeout)?;
    let executable = match compile {
        Ok(exe) => exe,
        Err(msg) => return Ok(build_report(false, Some(msg), None, timeout)),
    };
    let cmd = run_test_binary(root, &executable, root, nocapture, timeout)?;
    Ok(build_report(true, None, Some(cmd), timeout))
}

/// Compile and run an arbitrary (source, test) pair in an isolated staging crate.
/// Used by the verifier so learner files are never overwritten.
pub fn run_staged(
    root: &Path,
    source: &Path,
    test: &Path,
    timeout: Duration,
    compile_timeout: Duration,
) -> Result<RunReport, String> {
    let stage = root.join(".tokio-exercises/staging");
    fs::create_dir_all(&stage).map_err(|e| format!("staging 디렉터리 생성 실패: {e}"))?;
    let manifest = staged_manifest(source, test);
    fs::write(stage.join("Cargo.toml"), manifest)
        .map_err(|e| format!("staging Cargo.toml 쓰기 실패: {e}"))?;
    fs::create_dir_all(stage.join("src")).map_err(|e| e.to_string())?;
    // Keep a trivial src/main.rs so cargo never complains about a missing target.
    let _ = fs::write(stage.join("src/main.rs"), "fn main() {}\n");

    let target_dir = root.join("target/verify");
    let compile = compile_grade(root, &stage, &[], Some(&target_dir), compile_timeout)?;
    let executable = match compile {
        Ok(exe) => exe,
        Err(msg) => return Ok(build_report(false, Some(msg), None, timeout)),
    };
    let cmd = run_test_binary(root, &executable, root, false, timeout)?;
    Ok(build_report(true, None, Some(cmd), timeout))
}

fn staged_manifest(source: &Path, test: &Path) -> String {
    fn clean(path: &Path) -> String {
        path.to_string_lossy()
            .replace('\\', "/")
            .replace('"', "\\\"")
    }
    format!(
        r#"[package]
name = "verify-staged"
version = "0.1.0"
edition = "2021"
publish = false

[lib]
name = "exercise"
path = "{source}"

[[test]]
name = "grade"
path = "{test}"

[dependencies]
tokio = {{ version = "1", features = ["full", "test-util"] }}
tokio-util = {{ version = "0.7", features = ["rt", "codec"] }}
tokio-tungstenite = "0.30"
futures-util = "0.3"
bytes = "1"
serde = {{ version = "1", features = ["derive"] }}
serde_json = "1"

[workspace]
"#,
        source = clean(source),
        test = clean(test)
    )
}

pub fn build_output_block(report: &RunReport, ex: &Exercise, command: &str) -> OutputBlock {
    let passed = report.all_expected_passed(&ex.tests);
    let title = if !report.compiled {
        format!("{command}: COMPILE ERROR")
    } else if report.timed_out {
        format!("{command}: TIMEOUT ({}s)", report.timeout_secs)
    } else if passed && command.starts_with("CHECK") {
        format!(
            "CHECK: PASS ({}/{} tests, {}ms)",
            ex.tests.len(),
            ex.tests.len(),
            report.duration_ms
        )
    } else if report.exit_success {
        format!("{command}: OK ({}ms)", report.duration_ms)
    } else {
        let failed = report.tests.iter().filter(|t| !t.passed).count();
        format!(
            "{command}: FAIL ({} tests failed, {}ms)",
            failed, report.duration_ms
        )
    };

    let text = if !report.compiled {
        report.compiler_output.clone().unwrap_or_default()
    } else if report.timed_out {
        report.output.clone()
    } else if passed && command.starts_with("CHECK") {
        String::new()
    } else {
        report.output.clone()
    };
    OutputBlock { title, text }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_test_lines() {
        let out = "\nrunning 3 tests\ntest alpha ... ok\ntest beta ... FAILED\ntest gamma ... ignored\n\ntest result: FAILED. 1 passed; 1 failed; 1 ignored\n";
        let parsed = parse_grade_output(out);
        assert_eq!(parsed.len(), 2);
        assert_eq!(parsed[0].name, "alpha");
        assert!(parsed[0].passed);
        assert_eq!(parsed[1].name, "beta");
        assert!(!parsed[1].passed);
    }

    #[test]
    fn expected_tests_must_all_pass() {
        let report = RunReport {
            compiled: true,
            timed_out: false,
            exit_success: true,
            tests: vec![TestOutcome {
                name: "a".into(),
                passed: true,
            }],
            output: String::new(),
            compiler_output: None,
            duration_ms: 1,
            timeout_secs: 10,
        };
        assert!(report.all_expected_passed(&["a".into()]));
        assert!(!report.all_expected_passed(&["a".into(), "b".into()]));
    }
}
