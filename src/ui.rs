use crate::model::{ChapterInfo, Exercise, OutputBlock, Progress, Status};
use unicode_width::{UnicodeWidthChar, UnicodeWidthStr};

pub const BODY_WIDTH_CAP: usize = 110;

pub fn width_of(text: &str) -> usize {
    UnicodeWidthStr::width(text)
}

pub fn progress_bar(done: usize, total: usize, width: usize) -> String {
    if width == 0 {
        return String::new();
    }
    let ratio = if total == 0 {
        0.0
    } else {
        done as f64 / total as f64
    };
    let filled = ((ratio * width as f64).round() as usize).min(width);
    let mut out = String::new();
    for i in 0..width {
        out.push(if i < filled { '█' } else { '░' });
    }
    out
}

/// Truncate or pad a single line to exactly `width` terminal cells.
pub fn fit_line(text: &str, width: usize) -> String {
    let mut out = String::new();
    let mut used = 0usize;
    for ch in text.chars() {
        if ch == '\t' {
            for _ in 0..4 {
                if used >= width {
                    break;
                }
                out.push(' ');
                used += 1;
            }
            continue;
        }
        let w = UnicodeWidthChar::width(ch).unwrap_or(0);
        if used + w > width {
            break;
        }
        out.push(ch);
        used += w;
    }
    while used < width {
        out.push(' ');
        used += 1;
    }
    out
}

fn break_long_word(word: &str, width: usize) -> Vec<String> {
    let mut pieces = Vec::new();
    let mut current = String::new();
    let mut used = 0usize;
    for ch in word.chars() {
        let w = UnicodeWidthChar::width(ch).unwrap_or(0);
        if used + w > width && !current.is_empty() {
            pieces.push(std::mem::take(&mut current));
            used = 0;
        }
        current.push(ch);
        used += w;
    }
    if !current.is_empty() {
        pieces.push(current);
    }
    pieces
}

/// Wrap text to `width` terminal cells. Handles Korean wide characters, explicit
/// newlines, and long tokens such as URLs.
pub fn wrap_text(text: &str, width: usize) -> Vec<String> {
    let width = width.max(8);
    let mut out = Vec::new();
    for raw_line in text.split('\n') {
        let line = raw_line.replace('\t', "    ");
        if line.trim().is_empty() {
            out.push(String::new());
            continue;
        }
        let leading_spaces = line.chars().take_while(|c| *c == ' ').count();
        let content = &line[leading_spaces..];
        let mut current = String::new();
        let mut used = 0usize;
        let avail = width.saturating_sub(leading_spaces).max(8);

        for word in content.split(' ') {
            if word.is_empty() {
                continue;
            }
            let word_width = width_of(word);
            if current.is_empty() {
                if word_width <= avail {
                    current.push_str(word);
                    used = word_width;
                } else {
                    let pieces = break_long_word(word, avail);
                    let last = pieces.len().saturating_sub(1);
                    for (i, piece) in pieces.into_iter().enumerate() {
                        if i == last {
                            used = width_of(&piece);
                            current = piece;
                        } else {
                            out.push(format!("{}{}", " ".repeat(leading_spaces), piece));
                        }
                    }
                }
            } else if used + 1 + word_width <= avail {
                current.push(' ');
                current.push_str(word);
                used += 1 + word_width;
            } else {
                out.push(format!("{}{}", " ".repeat(leading_spaces), current));
                current = String::new();
                used = 0;
                if word_width <= avail {
                    current.push_str(word);
                    used = word_width;
                } else {
                    let pieces = break_long_word(word, avail);
                    let last = pieces.len().saturating_sub(1);
                    for (i, piece) in pieces.into_iter().enumerate() {
                        if i == last {
                            used = width_of(&piece);
                            current = piece;
                        } else {
                            out.push(format!("{}{}", " ".repeat(leading_spaces), piece));
                        }
                    }
                }
            }
        }
        if !current.is_empty() {
            out.push(format!("{}{}", " ".repeat(leading_spaces), current));
        }
    }
    if out.is_empty() {
        out.push(String::new());
    }
    out
}

fn push_heading(lines: &mut Vec<String>, title: &str) {
    lines.push(String::new());
    lines.push(title.to_string());
}

fn push_wrapped(lines: &mut Vec<String>, text: &str, width: usize, prefix: &str) {
    let indent = width_of(prefix);
    for (i, part) in text.split('\n').enumerate() {
        let wrapped = wrap_text(part, width.saturating_sub(indent));
        for (j, w) in wrapped.into_iter().enumerate() {
            if i == 0 && j == 0 {
                lines.push(format!("{prefix}{w}"));
            } else {
                lines.push(format!("{}{w}", " ".repeat(indent)));
            }
        }
    }
}

fn push_bullets(lines: &mut Vec<String>, items: &[String], width: usize, marker: &str) {
    let indent = width_of(marker);
    for item in items {
        let mut first = true;
        for (i, part) in item.split('\n').enumerate() {
            let wrapped = wrap_text(part, width.saturating_sub(indent).max(8));
            for (j, w) in wrapped.into_iter().enumerate() {
                if first && i == 0 && j == 0 {
                    lines.push(format!("{marker}{w}"));
                } else {
                    lines.push(format!("{}{w}", " ".repeat(indent)));
                }
                first = false;
            }
        }
    }
}

fn status_summary(exercises: &[Exercise], progress: &Progress) -> (usize, usize) {
    let done = exercises
        .iter()
        .filter(|e| progress.get(&e.id).status == Status::Passed)
        .count();
    (done, exercises.len())
}

pub fn build_exercise_lines(
    exercises: &[Exercise],
    ex: &Exercise,
    progress: &Progress,
    output: Option<&OutputBlock>,
    notice: Option<&str>,
    width: usize,
) -> Vec<String> {
    let width = width.clamp(40, BODY_WIDTH_CAP);
    let (done, total) = status_summary(exercises, progress);
    let bar_width = 18usize;
    let mut lines = Vec::new();
    lines.push(format!(
        "Tokio Exercises    [{}]  {}/{}",
        progress_bar(done, total, bar_width),
        done,
        total
    ));

    let entry = progress.get(&ex.id);
    lines.push(String::new());
    lines.push(format!("{} - {}", ex.chapter, ex.chapter_title));
    lines.push(format!("Exercise {} - {}", ex.id, ex.title));
    lines.push(format!(
        "Difficulty  {:<12} Type  {:<16} Time  ~{}m",
        ex.difficulty, ex.kind, ex.time_minutes
    ));
    lines.push(format!(
        "Status      {:<12} ({})    Attempts  {}    Hints  {}/{}",
        entry.status.label(),
        entry.status.korean(),
        entry.attempts,
        entry.hints_used.len(),
        ex.hints.len()
    ));
    lines.push(format!("File        {}", ex.source_rel()));

    if let Some(text) = notice {
        push_heading(&mut lines, "NOTICE");
        push_wrapped(&mut lines, text, width, "  ");
    }

    push_heading(&mut lines, "OBJECTIVE");
    push_wrapped(&mut lines, &ex.objective, width, "  ");

    push_heading(&mut lines, "REQUIREMENTS");
    push_bullets(&mut lines, &ex.requirements, width, "  - ");

    if !ex.constraints.is_empty() {
        push_heading(&mut lines, "CONSTRAINTS");
        push_bullets(&mut lines, &ex.constraints, width, "  - ");
    }

    push_heading(&mut lines, "TESTS");
    if entry.last_tests.is_empty() {
        lines.push("  아직 채점 기록이 없습니다. [c] Check로 채점하세요.".to_string());
    } else {
        for test in &entry.last_tests {
            let label = if test.passed { "PASS" } else { "FAIL" };
            lines.push(format!("  {label}  {}", test.name));
        }
    }

    if let Some(out) = output {
        push_heading(&mut lines, "OUTPUT");
        push_wrapped(&mut lines, &out.title, width, "  ");
        if !out.text.trim().is_empty() {
            for line in out.text.lines() {
                for wrapped in wrap_text(line, width.saturating_sub(2)) {
                    lines.push(format!("  {wrapped}"));
                }
            }
        }
    }

    push_heading(&mut lines, "THEORY");
    push_wrapped(&mut lines, &ex.theory, width, "  ");

    push_heading(&mut lines, "APIS");
    push_bullets(&mut lines, &ex.apis, width, "  - ");

    if !ex.manual_review.is_empty() {
        push_heading(&mut lines, "CODE REVIEW (자동 채점 외)");
        lines.push(
            "  아래 항목은 동작 테스트만으로 확인할 수 없어 직접 코드를 확인해야 합니다."
                .to_string(),
        );
        push_bullets(&mut lines, &ex.manual_review, width, "  - ");
    }

    push_heading(&mut lines, "DOCS");
    for doc in &ex.docs {
        push_wrapped(
            &mut lines,
            &format!("{} - {}", doc.title, doc.url),
            width,
            "  - ",
        );
    }

    lines
}

#[derive(Clone, Copy, Debug)]
pub struct WatchStyle {
    pub ansi: bool,
    pub links: bool,
}

const SGR_RESET: &str = "\x1b[0m";
const WATCH_INDENT: usize = 8;

fn sgr(style: WatchStyle, code: &str, text: &str) -> String {
    if style.ansi {
        format!("\x1b[{code}m{text}{SGR_RESET}")
    } else {
        text.to_string()
    }
}

fn file_url(path: &std::path::Path) -> String {
    let abs = std::fs::canonicalize(path).unwrap_or_else(|_| path.to_path_buf());
    let raw = abs.to_string_lossy().replace('\\', "/");
    let mut url = String::from("file://");
    if !raw.starts_with('/') {
        url.push('/');
    }
    for b in raw.bytes() {
        let keep = b.is_ascii_alphanumeric() || matches!(b, b'/' | b'-' | b'.' | b'_' | b'~');
        if keep {
            url.push(b as char);
        } else {
            url.push_str(&format!("%{b:02X}"));
        }
    }
    url
}

fn hyperlink(style: WatchStyle, text: &str, target: &str) -> String {
    if style.links {
        format!("\x1b]8;;{target}\x1b\\{text}\x1b]8;;\x1b\\")
    } else {
        text.to_string()
    }
}

fn watch_label(style: WatchStyle, name: &str) -> String {
    let padded = fit_line(name, WATCH_INDENT - 2);
    format!(" {} ", sgr(style, "1;36", &padded))
}

pub fn watch_paint(style: WatchStyle, code: &str, text: &str) -> String {
    sgr(style, code, text)
}

/// Minimal watch screen: exercise title + progress, clickable file path,
/// PASS/FAIL badge and (only on failure) compiler/test output. Everything else
/// (goal, requirements, theory, tests list, review) is left to the source file,
/// `check`/TUI, or an LLM.
pub fn build_watch_lines(
    exercises: &[Exercise],
    ex: &Exercise,
    progress: &Progress,
    output: Option<&OutputBlock>,
    note: Option<&str>,
    width: usize,
    style: WatchStyle,
) -> Vec<String> {
    let width = width.clamp(40, BODY_WIDTH_CAP);
    let (done, total) = status_summary(exercises, progress);
    let rule = sgr(style, "2", &"─".repeat(width));
    let mut lines = Vec::new();

    lines.push(rule.clone());
    let left = format!(" {} · {}", ex.id, ex.title);
    let right_plain = format!("{}/{} [{}] ", done, total, progress_bar(done, total, 8));
    let used = width_of(&left) + width_of(&right_plain);
    if width >= used + 2 {
        lines.push(format!(
            "{}{}{}",
            sgr(style, "1", &left),
            " ".repeat(width - used),
            sgr(style, "2", &right_plain)
        ));
    } else {
        lines.push(sgr(style, "1", &left));
    }
    lines.push(rule);

    let link_text = sgr(style, "4;36", &ex.source_rel());
    let link = hyperlink(style, &link_text, &file_url(&ex.source_path()));
    lines.push(format!("{}{link}", watch_label(style, "파일")));

    if let Some(text) = note {
        lines.push(format!(" {}", sgr(style, "2", text)));
    }

    if let Some(out) = output {
        let title = out
            .title
            .strip_prefix("CHECK: ")
            .unwrap_or(out.title.as_str());
        let ok = title.starts_with("PASS");
        let icon = if ok { "✓" } else { "✗" };
        let badge = sgr(
            style,
            if ok { "1;32" } else { "1;31" },
            &format!("{icon} {title}"),
        );
        lines.push(format!("{}{badge}", watch_label(style, "결과")));

        if !ok && !out.text.trim().is_empty() {
            let wrapped = wrap_text(&out.text, width.saturating_sub(WATCH_INDENT).max(8));
            let mut first = true;
            let mut prev_blank = false;
            for part in wrapped {
                if part.is_empty() {
                    if !prev_blank {
                        lines.push(String::new());
                    }
                    prev_blank = true;
                    continue;
                }
                prev_blank = false;
                if first {
                    lines.push(format!("{}{part}", watch_label(style, "출력")));
                    first = false;
                } else {
                    lines.push(format!("{}{part}", " ".repeat(WATCH_INDENT)));
                }
            }
        }
    }

    lines
}

pub fn build_review_lines(ex: &Exercise, width: usize) -> Vec<String> {
    let width = width.clamp(40, BODY_WIDTH_CAP);
    let mut lines = Vec::new();
    lines.push(format!("AFTER SOLUTION - Exercise {} {}", ex.id, ex.title));
    lines.push("통과했습니다. 핵심만 짧게 복습하고 다음 문제로 넘어가세요.".to_string());

    let sections: [(&str, &str); 4] = [
        ("무엇을 배웠는가", &ex.after_solution.learned),
        ("왜 동작하는가", &ex.after_solution.why),
        ("컴파일러가 보장하는 것", &ex.after_solution.compiler),
        ("런타임이 하는 일", &ex.after_solution.runtime),
    ];
    for (title, body) in sections {
        push_heading(&mut lines, title);
        push_wrapped(&mut lines, body, width, "  ");
    }
    push_heading(&mut lines, "흔한 실수");
    push_bullets(&mut lines, &ex.after_solution.mistakes, width, "  - ");
    push_heading(&mut lines, "실무에서는");
    push_wrapped(&mut lines, &ex.after_solution.real_world, width, "  ");
    lines
}

pub fn build_hint_lines(ex: &Exercise, revealed_level: u32, width: usize) -> Vec<String> {
    let width = width.clamp(40, BODY_WIDTH_CAP);
    let mut lines = Vec::new();
    lines.push(format!("HINTS - Exercise {} {}", ex.id, ex.title));
    lines.push(format!(
        "공개한 힌트: {} / {}   (정답 전체는 `solution {}` 명령으로만 확인할 수 있습니다.)",
        revealed_level.min(ex.hints.len() as u32),
        ex.hints.len(),
        ex.id
    ));
    let reveal = revealed_level.min(ex.hints.len() as u32);
    for (idx, hint) in ex.hints.iter().enumerate() {
        let level = idx as u32 + 1;
        lines.push(String::new());
        if level <= reveal {
            lines.push(format!("Hint {level} / {}", ex.hints.len()));
            push_wrapped(&mut lines, hint, width, "  ");
        } else {
            lines.push(format!(
                "Hint {level} / {}  (아직 공개되지 않음 - h 키)",
                ex.hints.len()
            ));
        }
    }
    lines
}

pub fn build_list_lines(
    exercises: &[Exercise],
    chapters: &[ChapterInfo],
    progress: &Progress,
    width: usize,
) -> Vec<String> {
    let width = width.clamp(40, BODY_WIDTH_CAP);
    let (done, total) = status_summary(exercises, progress);
    let mut lines = Vec::new();
    lines.push(format!(
        "Tokio Exercises - Curriculum    [{}]  {}/{}",
        progress_bar(done, total, 18),
        done,
        total
    ));
    lines.push("범례: [x] 통과  [~] 재검토 필요  [>] 진행 중  [ ] 시작 전  [-] 건너뜀   ( > 는 현재 문제 )".to_string());
    lines.push("상태 표시: P=통과, R=재검토, I=진행 중, S=건너뜀, .=시작 전   (* = 정답 열람)".to_string());

    for chapter in chapters {
        let c_done = chapter
            .exercise_ids
            .iter()
            .filter(|id| progress.get(id).status == Status::Passed)
            .count();
        let c_total = chapter.exercise_ids.len();
        let bar = progress_bar(c_done, c_total, 10);
        lines.push(String::new());
        let title = format!("Chapter {} - {}", chapter.number, chapter.title);
        let stats = format!("{c_done}/{c_total} [{bar}]");
        let pad = width.saturating_sub(width_of(&title) + width_of(&stats));
        if pad >= 2 {
            lines.push(format!("{title}{}{stats}", " ".repeat(pad)));
        } else {
            lines.push(title);
            lines.push(stats);
        }
        for id in &chapter.exercise_ids {
            if let Some(ex) = exercises.iter().find(|e| e.id == *id) {
                let entry = progress.get(&ex.id);
                let current_mark = if progress.current.as_deref() == Some(ex.id.as_str()) {
                    ">"
                } else {
                    " "
                };
                let status_short = match entry.status {
                    Status::Passed => "P",
                    Status::NeedsReview => "R",
                    Status::InProgress => "I",
                    Status::Skipped => "S",
                    Status::NotStarted => ".",
                };
                let title = if entry.solution_viewed {
                    format!("{} *", ex.title)
                } else {
                    ex.title.clone()
                };
                let prefix = format!(
                    "{current_mark} {} {}  {:<3} {:03}  {}",
                    entry.status.mark(),
                    status_short,
                    ex.id,
                    ex.difficulty_short(),
                    title
                );
                if width_of(&prefix) > width {
                    lines.push(format!(
                        "{}…",
                        truncate_to(&prefix, width.saturating_sub(1))
                    ));
                } else {
                    lines.push(prefix);
                }
            }
        }
    }
    lines.push(String::new());
    lines.push("진행 상태는 `.tokio-exercises/progress.json`에 저장됩니다. 파일을 수정하면 통과한 문제는 Needs Review로 바뀝니다.".to_string());
    lines
}

fn truncate_to(text: &str, width: usize) -> String {
    let mut out = String::new();
    let mut used = 0;
    for ch in text.chars() {
        let w = UnicodeWidthChar::width(ch).unwrap_or(0);
        if used + w > width {
            break;
        }
        out.push(ch);
        used += w;
    }
    out
}

impl Exercise {
    pub fn difficulty_short(&self) -> &'static str {
        match self.difficulty.as_str() {
            "Beginner" => "BEG",
            "Intermediate" => "INT",
            "Advanced" => "ADV",
            "Challenge" => "CHL",
            "Capstone" => "CAP",
            _ => "???",
        }
    }
}

pub fn chapter_stats(
    _exercises: &[Exercise],
    chapters: &[ChapterInfo],
    progress: &Progress,
) -> Vec<(String, usize, usize)> {
    chapters
        .iter()
        .map(|ch| {
            let done = ch
                .exercise_ids
                .iter()
                .filter(|id| progress.get(id).status == Status::Passed)
                .count();
            (
                format!("{} - {}", ch.number, ch.title),
                done,
                ch.exercise_ids.len(),
            )
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn wide_characters_are_measured_as_two_cells() {
        assert_eq!(width_of("가"), 2);
        assert_eq!(width_of("a가"), 3);
        assert_eq!(fit_line("가나다", 4), "가나");
        assert_eq!(fit_line("가나다", 5), "가나 ");
        assert_eq!(fit_line("abcdef", 4), "abcd");
    }

    fn sample_exercise() -> Exercise {
        let toml = r#"
id = "001"
slug = "s001"
title = "demo"
chapter = "00"
chapter_title = "c"
chapter_dir = "00_c"
difficulty = "Beginner"
kind = "Implementation"
time_minutes = 5
objective = "o"
theory = "t"
apis = []
requirements = []
constraints = []
tests = ["a"]
hints = ["h1", "h2", "h3"]
[after_solution]
learned = "l"
why = "w"
compiler = "c"
runtime = "r"
mistakes = []
real_world = "rw"
"#;
        let mut ex: Exercise = toml::from_str(toml).unwrap();
        ex.finish(std::path::PathBuf::from("."));
        ex
    }

    #[test]
    fn watch_lines_plain_have_no_escape_codes() {
        let ex = sample_exercise();
        let exercises = vec![ex.clone()];
        let progress = Progress::default();
        let lines = build_watch_lines(
            &exercises,
            &ex,
            &progress,
            None,
            Some("저장하세요"),
            90,
            WatchStyle {
                ansi: false,
                links: false,
            },
        );
        let joined = lines.join("\n");
        assert!(!joined.contains('\x1b'));
        assert!(joined.contains("001 · demo"));
        assert!(joined.contains("exercises/00_c/001_s001/src/lib.rs"));
        assert!(joined.contains("저장하세요"));
        assert!(!joined.contains("목표"));
        assert!(!joined.contains("테스트"));
    }

    #[test]
    fn watch_file_link_uses_osc8_and_ansi_styles() {
        let ex = sample_exercise();
        let exercises = vec![ex.clone()];
        let progress = Progress::default();
        let lines = build_watch_lines(
            &exercises,
            &ex,
            &progress,
            None,
            None,
            90,
            WatchStyle {
                ansi: true,
                links: true,
            },
        );
        let joined = lines.join("\n");
        assert!(joined.contains("\x1b]8;;file://"));
        assert!(joined.contains("exercises/00_c/001_s001/src/lib.rs"));
        assert!(joined.contains("\x1b]8;;\x1b\\"));
        assert!(joined.contains("\x1b[1m"));
    }

    #[test]
    fn progress_bar_has_exact_width() {
        assert_eq!(progress_bar(0, 10, 10), "░░░░░░░░░░");
        assert_eq!(progress_bar(5, 10, 10), "█████░░░░░");
        assert_eq!(progress_bar(10, 10, 10), "██████████");
        assert_eq!(width_of(&progress_bar(3, 7, 24)), 24);
    }

    #[test]
    fn wraps_without_exceeding_width() {
        let text = "Tokio runtime은 비동기 태스크를 실행하는 실행기(executor)입니다. 아주 긴 URL https://docs.rs/tokio/latest/tokio/task/fn.spawn.html 도 줄바꿈합니다.";
        let wrapped = wrap_text(text, 30);
        assert!(wrapped.len() > 2);
        for line in &wrapped {
            assert!(width_of(line) <= 30, "line too wide: {line:?}");
        }
        assert!(wrapped.iter().any(|line| line.contains("Tokio")));

        // A single long token must be broken into pieces without losing characters.
        let url = "https://docs.rs/tokio/latest/tokio/task/fn.spawn.html";
        let pieces = wrap_text(url, 20);
        assert!(pieces.len() > 1);
        assert!(pieces.iter().all(|piece| width_of(piece) <= 20));
        assert_eq!(pieces.concat(), url);
    }

    #[test]
    fn empty_paragraphs_preserved() {
        let wrapped = wrap_text("a\n\nb", 20);
        assert_eq!(wrapped, vec!["a", "", "b"]);
    }
}
