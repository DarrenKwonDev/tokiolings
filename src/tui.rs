use crate::cli::{editor_command, Ctx, COMPILE_TIMEOUT, TEST_TIMEOUT};
use crate::content::file_hash;
use crate::model::{Exercise, OutputBlock, Status};
use crate::runner::{build_output_block, run_workspace_exercise, RunReport};
use crate::state::{apply_check, mark_skipped, next_target, persist_progress, record_hint};
use crate::ui::{
    build_exercise_lines, build_hint_lines, build_list_lines, build_review_lines, fit_line,
};
use crossterm::cursor::{Hide, MoveTo, Show};
use crossterm::event::{self, Event, KeyCode, KeyEvent, KeyEventKind, KeyModifiers};
use crossterm::terminal::{
    disable_raw_mode, enable_raw_mode, size, Clear, ClearType, EnterAlternateScreen,
    LeaveAlternateScreen,
};
use crossterm::{execute, queue};
use std::io::{self, Write};
use std::time::Duration;

#[derive(Debug, Clone, PartialEq, Eq)]
enum View {
    Exercise,
    List,
    Hint { level: u32 },
    Review,
}

struct TuiState {
    view: View,
    scroll: usize,
    max_scroll: usize,
    viewport: usize,
    output: Option<OutputBlock>,
    notice: Option<String>,
    last_hash: Option<String>,
    jump_to_output: bool,
    jump_to_current_in_list: bool,
}

impl TuiState {
    fn new(ctx: &Ctx) -> Self {
        let current = ctx.exercises.get(ctx.current_index());
        let last_hash = current.and_then(|ex| file_hash(&ex.source_path()));
        Self {
            view: View::Exercise,
            scroll: 0,
            max_scroll: 0,
            viewport: 20,
            output: None,
            notice: None,
            last_hash,
            jump_to_output: false,
            jump_to_current_in_list: false,
        }
    }
}

fn enter_terminal() -> io::Result<()> {
    enable_raw_mode()?;
    let mut out = io::stdout();
    execute!(out, EnterAlternateScreen, Hide)?;
    Ok(())
}

fn leave_terminal() {
    let _ = disable_raw_mode();
    let mut out = io::stdout();
    let _ = execute!(out, LeaveAlternateScreen, Show, MoveTo(0, 0));
}

fn current_exercise(ctx: &Ctx) -> Exercise {
    ctx.exercises[ctx.current_index()].clone()
}

fn switch_to(ctx: &mut Ctx, state: &mut TuiState, id: &str) -> Result<(), String> {
    ctx.progress.current = Some(id.to_string());
    persist_progress(&ctx.root, &ctx.progress)?;
    let ex = current_exercise(ctx);
    state.view = View::Exercise;
    state.scroll = 0;
    state.output = None;
    state.notice = None;
    state.jump_to_output = false;
    state.last_hash = file_hash(&ex.source_path());
    Ok(())
}

fn perform_check(ctx: &mut Ctx, state: &mut TuiState) -> Result<(), String> {
    let ex = current_exercise(ctx);
    let before_hash = file_hash(&ex.source_path());
    let report: RunReport =
        run_workspace_exercise(&ctx.root, &ex, false, TEST_TIMEOUT, COMPILE_TIMEOUT)?;
    let passed = report.all_expected_passed(&ex.tests);
    let records = report.records(&ex.tests);
    let label = report.outcome_label(passed);
    let after_hash = file_hash(&ex.source_path());
    apply_check(
        &mut ctx.progress,
        &ex,
        passed,
        records,
        label,
        after_hash.clone(),
    );
    persist_progress(&ctx.root, &ctx.progress)?;
    state.output = Some(build_output_block(&report, &ex, "CHECK"));
    state.notice = None;
    // If the file changed while cargo was compiling, the next watch tick re-checks it.
    state.last_hash = before_hash;
    if passed {
        state.view = View::Review;
        state.scroll = 0;
    } else {
        state.view = View::Exercise;
        state.jump_to_output = true;
    }
    Ok(())
}

fn perform_run(ctx: &mut Ctx, state: &mut TuiState) -> Result<(), String> {
    let ex = current_exercise(ctx);
    let report = run_workspace_exercise(&ctx.root, &ex, true, TEST_TIMEOUT, COMPILE_TIMEOUT)?;
    state.output = Some(build_output_block(&report, &ex, "RUN"));
    state.notice = None;
    state.view = View::Exercise;
    state.jump_to_output = true;
    Ok(())
}

fn reveal_hint(ctx: &mut Ctx, state: &mut TuiState, level: Option<u32>) -> Result<(), String> {
    let ex = current_exercise(ctx);
    let max_level = ex.hints.len() as u32;
    if max_level == 0 {
        state.notice = Some("이 문제에는 힌트가 없습니다.".to_string());
        return Ok(());
    }
    let entry = ctx.progress.get(&ex.id);
    let next = entry
        .hints_used
        .iter()
        .copied()
        .max()
        .unwrap_or(0)
        .saturating_add(1)
        .min(max_level);
    let level = level.unwrap_or(next).clamp(1, max_level);
    record_hint(&mut ctx.progress, &ex.id, level);
    persist_progress(&ctx.root, &ctx.progress)?;
    state.view = View::Hint { level };
    state.scroll = 0;
    Ok(())
}

fn go_next(ctx: &mut Ctx, state: &mut TuiState, forward: bool) -> Result<(), String> {
    let target = next_target(
        &ctx.exercises,
        &ctx.progress,
        ctx.progress.current.as_deref(),
        forward,
    );
    match target {
        Some(id) => switch_to(ctx, state, &id),
        None => {
            state.view = View::Exercise;
            state.scroll = 0;
            state.notice = Some(if forward {
                "모든 문제를 통과했습니다. `l`로 전체 목록을 확인하세요.".to_string()
            } else {
                "이전 미해결 문제가 없습니다.".to_string()
            });
            Ok(())
        }
    }
}

fn skip_current(ctx: &mut Ctx, state: &mut TuiState) -> Result<(), String> {
    let ex = current_exercise(ctx);
    mark_skipped(&mut ctx.progress, &ex.id, true);
    persist_progress(&ctx.root, &ctx.progress)?;
    let target = next_target(&ctx.exercises, &ctx.progress, Some(ex.id.as_str()), true);
    match target {
        Some(id) => switch_to(ctx, state, &id),
        None => {
            state.view = View::List;
            state.scroll = usize::MAX / 2;
            Ok(())
        }
    }
}

fn open_editor(ctx: &mut Ctx, state: &mut TuiState) -> Result<(), String> {
    let ex = current_exercise(ctx);
    let path = ex.source_path();
    let _ = disable_raw_mode();
    {
        let mut out = io::stdout();
        let _ = execute!(out, LeaveAlternateScreen, Show, MoveTo(0, 0));
        let _ = out.flush();
    }
    let status = editor_command(&path).status();
    let _ = enable_raw_mode();
    {
        let mut out = io::stdout();
        let _ = execute!(out, EnterAlternateScreen, Hide, Clear(ClearType::All));
        let _ = out.flush();
    }
    match status {
        Ok(s) if s.success() => {}
        Ok(s) => eprintln!("에디터가 정상 종료되지 않았습니다: {s}"),
        Err(err) => eprintln!("에디터 실행 실패: {err}"),
    }
    // After returning from the editor, grade immediately.
    perform_check(ctx, state)
}

fn open_review(ctx: &Ctx, state: &mut TuiState) {
    let ex = current_exercise(ctx);
    let entry = ctx.progress.get(&ex.id);
    if entry.status == Status::Passed
        || entry.status == Status::NeedsReview
        || !entry.last_tests.is_empty()
    {
        state.view = View::Review;
        state.scroll = 0;
    } else {
        state.notice =
            Some("아직 통과한 문제가 아닙니다. [c] Check로 먼저 채점하세요.".to_string());
    }
}

fn build_body(ctx: &Ctx, state: &TuiState, width: usize) -> Vec<String> {
    let ex = current_exercise(ctx);
    match &state.view {
        View::Exercise => build_exercise_lines(
            &ctx.exercises,
            &ex,
            &ctx.progress,
            state.output.as_ref(),
            state.notice.as_deref(),
            width,
        ),
        View::List => build_list_lines(&ctx.exercises, &ctx.chapters, &ctx.progress, width),
        View::Hint { level } => build_hint_lines(&ex, *level, width),
        View::Review => build_review_lines(&ex, width),
    }
}

fn footer_lines(view: &View, width: usize) -> Vec<String> {
    match view {
        View::Exercise => vec![
            "[e] Edit  [r] Run  [c] Check  [h] Hint  [n] Next  [p] Prev".to_string(),
            "[l] List  [s] Skip  [i] Review  [g/G] Top/Bottom  [j/k] Scroll  [q] Quit".to_string(),
        ],
        View::List => vec![
            "[j/k] Scroll  [g/G] Top/Bottom  [n] Next  [p] Prev".to_string(),
            "[Esc/l] Back  [c] Check current  [q] Quit".to_string(),
        ],
        View::Hint { .. } => vec![
            "[h] Next Hint  [j/k] Scroll  [g/G] Top/Bottom".to_string(),
            "[Esc] Back  [q] Quit".to_string(),
        ],
        View::Review => vec![
            "[n] Next  [p] Prev  [e] Edit  [Esc] Back".to_string(),
            "[j/k] Scroll  [g/G] Top/Bottom  [q] Quit".to_string(),
        ],
    }
    .into_iter()
    .map(|line| fit_line(&line, width))
    .collect()
}

fn draw(ctx: &Ctx, state: &mut TuiState) -> io::Result<()> {
    let (cols, rows) = size().unwrap_or((100, 32));
    let width = (cols as usize).max(40);
    let height = (rows as usize).max(10);
    let footer_count = 3usize; // separator + two command lines
    let viewport = height.saturating_sub(footer_count).max(1);
    state.viewport = viewport;
    // Leave the last terminal column unused to avoid auto-wrap at the right edge.
    let usable = width.saturating_sub(1).max(1);

    let mut body = build_body(ctx, state, usable);

    if state.jump_to_current_in_list {
        let id = current_exercise(ctx).id;
        let needle = format!("  {id}  ");
        if let Some(pos) = body.iter().position(|l| l.contains(&needle)) {
            state.scroll = pos.saturating_sub(3);
        } else {
            state.scroll = 0;
        }
        state.jump_to_current_in_list = false;
    }
    if state.jump_to_output {
        if let Some(pos) = body.iter().position(|l| l == "OUTPUT") {
            state.scroll = pos.saturating_sub(1);
        } else {
            state.scroll = 0;
        }
        state.jump_to_output = false;
    }

    state.max_scroll = body.len().saturating_sub(viewport);
    if state.scroll > state.max_scroll {
        state.scroll = state.max_scroll;
    }

    // Keep a blank filler row between the body and footer when the body is short.
    let body_end = body.len().min(state.scroll + viewport);
    let visible: Vec<String> = body.drain(state.scroll.min(body.len())..body_end).collect();

    let mut out = io::stdout().lock();
    queue!(out, Hide)?;
    for row in 0..height {
        queue!(out, MoveTo(0, row as u16), Clear(ClearType::UntilNewLine))?;
        let line = if row < visible.len() {
            fit_line(&visible[row], usable)
        } else if row == height - footer_count {
            let label = if state.max_scroll == 0 {
                "─".repeat(usable)
            } else {
                let text = format!("─ Scroll {}/{} ", state.scroll + 1, state.max_scroll + 1);
                let mut t = text;
                while crate::ui::width_of(&t) < usable {
                    t.push('─');
                }
                t
            };
            fit_line(&label, usable)
        } else {
            " ".repeat(usable)
        };
        queue!(out, crossterm::style::Print(line))?;
    }
    let footers = footer_lines(&state.view, usable);
    for (i, line) in footers.iter().enumerate() {
        let row = height - 2 + i;
        queue!(
            out,
            MoveTo(0, row as u16),
            Clear(ClearType::UntilNewLine),
            crossterm::style::Print(line)
        )?;
    }
    queue!(out, Show, MoveTo(0, 0))?;
    out.flush()
}

fn adjust_scroll(state: &mut TuiState, code: KeyCode) {
    let page = state.viewport.max(1);
    match code {
        KeyCode::Down | KeyCode::Char('j') => {
            state.scroll = state.scroll.saturating_add(1);
        }
        KeyCode::Up | KeyCode::Char('k') => {
            state.scroll = state.scroll.saturating_sub(1);
        }
        KeyCode::PageDown | KeyCode::Char(' ') => {
            state.scroll = state.scroll.saturating_add(page);
        }
        KeyCode::PageUp => {
            state.scroll = state.scroll.saturating_sub(page);
        }
        KeyCode::Home | KeyCode::Char('g') => state.scroll = 0,
        KeyCode::End | KeyCode::Char('G') => state.scroll = state.max_scroll,
        _ => {}
    }
}

/// Returns Ok(true) to continue, Ok(false) to quit.
fn handle_key(
    ctx: &mut Ctx,
    state: &mut TuiState,
    key: KeyEvent,
    width: usize,
) -> Result<bool, String> {
    if key.kind != KeyEventKind::Press {
        return Ok(true);
    }
    if key.modifiers.contains(KeyModifiers::CONTROL)
        && matches!(key.code, KeyCode::Char('c') | KeyCode::Char('C'))
    {
        return Ok(false);
    }

    if matches!(
        key.code,
        KeyCode::Down
            | KeyCode::Up
            | KeyCode::PageDown
            | KeyCode::PageUp
            | KeyCode::Home
            | KeyCode::End
            | KeyCode::Char('j')
            | KeyCode::Char('k')
            | KeyCode::Char('g')
            | KeyCode::Char('G')
    ) {
        adjust_scroll(state, key.code);
        return Ok(true);
    }

    match &state.view {
        View::Exercise => match key.code {
            KeyCode::Char('q') => return Ok(false),
            KeyCode::Char('c') => perform_check(ctx, state)?,
            KeyCode::Char('r') => perform_run(ctx, state)?,
            KeyCode::Char('h') => reveal_hint(ctx, state, None)?,
            KeyCode::Char('n') => go_next(ctx, state, true)?,
            KeyCode::Char('p') => go_next(ctx, state, false)?,
            KeyCode::Char('s') => skip_current(ctx, state)?,
            KeyCode::Char('e') => open_editor(ctx, state)?,
            KeyCode::Char('i') => open_review(ctx, state),
            KeyCode::Char('l') => {
                state.view = View::List;
                state.scroll = 0;
                state.jump_to_current_in_list = true;
            }
            _ => {}
        },
        View::List => match key.code {
            KeyCode::Char('q') => return Ok(false),
            KeyCode::Esc | KeyCode::Char('l') => {
                state.view = View::Exercise;
                state.scroll = 0;
            }
            KeyCode::Char('n') => go_next(ctx, state, true)?,
            KeyCode::Char('p') => go_next(ctx, state, false)?,
            KeyCode::Char('c') => {
                state.view = View::Exercise;
                perform_check(ctx, state)?;
            }
            _ => {}
        },
        View::Hint { level } => {
            let level = *level;
            match key.code {
                KeyCode::Char('q') => return Ok(false),
                KeyCode::Esc => {
                    state.view = View::Exercise;
                    state.scroll = 0;
                }
                KeyCode::Char('h') => {
                    let ex = current_exercise(ctx);
                    let max_level = ex.hints.len() as u32;
                    if level < max_level {
                        reveal_hint(ctx, state, Some(level + 1))?;
                    } else {
                        // Stay on the last hint; no new state to persist.
                        state.view = View::Hint { level: max_level };
                    }
                }
                _ => {}
            }
        }
        View::Review => match key.code {
            KeyCode::Char('q') => return Ok(false),
            KeyCode::Esc => {
                state.view = View::Exercise;
                state.scroll = 0;
            }
            KeyCode::Char('n') => go_next(ctx, state, true)?,
            KeyCode::Char('p') => go_next(ctx, state, false)?,
            KeyCode::Char('e') => open_editor(ctx, state)?,
            _ => {}
        },
    }
    let _ = width;
    Ok(true)
}

fn tui_loop(ctx: &mut Ctx) -> Result<i32, String> {
    let mut state = TuiState::new(ctx);
    loop {
        draw(ctx, &mut state).map_err(|e| format!("화면을 그리지 못했습니다: {e}"))?;
        let (cols, _) = size().unwrap_or((100, 32));
        let width = cols as usize;

        if event::poll(Duration::from_millis(200)).map_err(|e| format!("키 입력 대기 실패: {e}"))?
        {
            match event::read().map_err(|e| format!("키 입력 읽기 실패: {e}"))? {
                Event::Key(key) => {
                    if !handle_key(ctx, &mut state, key, width)? {
                        break;
                    }
                }
                Event::Resize(_, _) => {}
                _ => {}
            }
        }

        // Auto re-grade when the learner saves the current exercise in another window.
        if state.view == View::Exercise {
            let ex = current_exercise(ctx);
            let current_hash = file_hash(&ex.source_path());
            if current_hash != state.last_hash {
                // Debounce so a multi-write save settles before compiling.
                std::thread::sleep(Duration::from_millis(80));
                perform_check(ctx, &mut state)?;
            }
        }
    }
    Ok(0)
}

pub fn run_tui(ctx: &mut Ctx) -> Result<i32, String> {
    enter_terminal().map_err(|e| format!("터미널 초기화 실패: {e}"))?;
    let result = tui_loop(ctx);
    leave_terminal();
    match result {
        Ok(code) => Ok(code),
        Err(err) => Err(err),
    }
}
