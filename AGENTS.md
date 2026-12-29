# AGENTS.md — tokiolings (Tokio Exercises) 개발 가이드

이 문서는 저장소를 이어서 개발·유지보수하는 **에이전트/개발자**용이다. 학습자 사용법은 `README.md`, 전체 목차는 `CURRICULUM.md`를 본다.

## 1. 요약과 현재 상태

- Tokio/async Rust를 Rustlings 스타일로 배우는 로컬 실습 프로젝트. 저장소: <https://github.com/DarrenKwonDev/tokiolings>
- **107문제 / 15챕터 / 346 자동 채점 테스트**. Chapter 13은 mock 트레이딩 Capstone, Chapter 14(101~107)는 StreamExt/VWAP, WebSocket 시세 구독, start_paused 테스트, Integration Quiz.
- 마지막 전체 `cargo run -- verify` 결과: **107/107**, metadata/initial/ref×2/wrong 모두 107/107, 346 테스트.
- 학습자 파일: `exercises/<chapter>/<id>_<slug>/src/lib.rs`. 채점 테스트: `templates/tests/`. 정답/오답: `solutions/`, `wrong_solutions/`. 진행도: `.tokio-exercises/progress.json`(git 무시).
- 요구사항: Rust 1.85+, macOS/Linux. `cargo fetch`/`cargo build` 이후 오프라인 동작. Windows 미지원.

## 2. 에이전트 교육 역할

- 학습자 코드를 대신 작성하지 말고, 질문 시 현재 코드를 먼저 확인한 뒤 개념 → 방향 순으로 설명한다.
- 정답 전체는 명시적 요청(`solution`) 때만 제공한다. 컴파일 에러는 원인 중심으로 설명한다.
- 테스트 통과와 좋은 구현을 구분한다. 자동 테스트가 검증 못 하는 항목은 `CODE REVIEW (자동 채점 외)`로 표시되어 있으니 자동 검증했다고 말하지 않는다.
- OS thread / Tokio task / Future를 구분하고, API 보장과 구현 세부를 구분해 답한다. 한국어로 답하되 기술 용어는 영어 원어를 병기한다.
- 학습자 `src/lib.rs`와 `progress.json`을 검증 목적으로 덮어쓰지 않는다. 정답 확인은 `solutions/` 또는 `cargo run -- solution <id>`.

## 3. 아키텍처 (`src/`)

| 파일 | 역할 |
|---|---|
| `main.rs` | `cli::run()` 호출 |
| `cli.rs` | 명령 파싱·구현, 줄 단위 REPL, `watch` 루프, `sync`/`goto` 처리 |
| `tui.rs` | crossterm alternate-screen TUI, 키 처리, 에디터 연동, 해시 폴링 자동 재채점 |
| `runner.rs` | 문제 패키지/staging 컴파일, 테스트 실행 파일 직접 실행, timeout·process-group kill, 결과 파싱, `staged_manifest` |
| `state.rs` | 상태 전이, `Needs Review` 동기화, `next_target`, 진행도 저장/손상 백업, `persist_progress` |
| `content.rs` | 루트 탐색, `exercise.toml` 로딩, FNV-1a 해시, 테스트 이름 추출 |
| `ui.rs` | 화면 라인 생성(목록·힌트·해설·TUI·`build_watch_lines`), 한글 폭/줄바꿈, ANSI/OSC 8 링크 |
| `model.rs` | 직렬화 모델(`Exercise`, `Progress`, `Status`, `ExerciseProgress`) |
| `sync.rs` | git `progress` 브랜치 스냅샷 push/pull, 자동 자식 프로세스, 잠금, worktree |
| `verify.rs` | staging에서 메타/초기/정답 2회/오답 검증 |

### 실행·채점 흐름

1. `load_ctx`: 루트·문제·진행도 로드 → `sync_reviews`로 Passed 소스 해시 변화를 `NeedsReview`에 반영 → `ensure_current`.
2. `check`: `cargo test -p tokio-exercises-<id> --no-run --message-format=json`으로 테스트 실행 파일을 찾고 `--test-threads=1`로 직접 실행. 컴파일 300초, 실행 10초 timeout, 각각 별도 프로세스 그룹 + `SIGKILL`.
3. `apply_check`: `attempts`, `last_tests`, `last_result`, `status`, `source_hash`, 최초 통과 시 `completed_at` 갱신.
4. `run`은 `--nocapture` 테스트만 실행하고 진행도를 갱신하지 않는다. `check`만 기록한다.
5. `verify`: `.tokio-exercises/staging`의 `verify-staged` crate로 `templates/`/`solutions/`/`wrong_solutions/`를 직접 컴파일.(`target/verify` 공유, 학습자 파일·진행도 불변)

### 문제 패키지

- 각 문제는 workspace member(`tokio-exercises-<id>`), 라이브러리 이름은 모두 `exercise`라 테스트는 `use exercise::*;`.
- Cargo 테스트 타깃은 `templates/tests/<id>_<slug>.rs`를 가리킨다. 문제 폴더의 `tests/grade.rs`는 열람용 사본이며 수정해도 채점에 영향 없고 `reset`이 복원한다.
- Workspace `default-members = ["."]`라 루트 `cargo test`는 CLI 테스트만 실행한다.

### CLI / TUI 요약

- 학습자 명령: `watch`, `list`, `status`, `next`, `prev`, `goto`, `hint`, `check`, `run`, `edit`, `skip/unskip`, `solution`, `reset`, `lesson`, `sync`. 자세한 사용법은 `README.md`.
- 개발/검증 명령: `check-all`, `verify`, `help`. TUI 키: `c/j/k/g/G/PgUp/PgDn/h/e/n/p/s/l/i/r/q`.
- `watch`: 파일 저장마다 자동 채점, 통과 시 `progress.current`를 다음 미해결 문제로 옮겨 새 파일을 감시. 화면은 `build_watch_lines`의 최소 버전(제목·진행도·파일 OSC 8 링크·PASS/FAIL·실패 시 출력만, 한 번에 한 문제). 통과 시 화면을 지우고 `✓ Exercise NNN 통과` 배너 + 다음 문제만 표시. 모든 문제 통과 시 종료.
- `watch`/대화형 시작 시 자동 pull, 저장 시 자동 push(아래 6절). `hint <숫자>` 단일 숫자는 문제 번호(001~107); 레벨은 `hint <id> <level>`/`hint current <level>`. `run` vs `check` 차이 유지.

## 4. 진행도/상태 계약

- `Status`: `NotStarted`, `InProgress`, `Passed`, `NeedsReview`, `Skipped`.
- 통과 → `Passed`, `source_hash` 저장, 최초 통과 시 `completed_at`. 실패 → 저장 해시가 있으면 `NeedsReview`, 없으면 `InProgress`(Skipped였다가 실패해도 `InProgress`).
- `sync_reviews`: Passed인데 현재 해시가 다르면 `NeedsReview`; NeedsReview인데 해시가 같으면 `Passed`.
- `solution_viewed`: `solution` 실행 시 기록, `list` 제목 뒤 `*`, `status`에 개수, `reset` 시 초기화.
- `Progress.saved_at_ms`: `save_progress`가 매 저장 시 클론에 기록하며 sync freshness 비교에 사용.
- `next_target`: 현재 다음/이전부터 순환하며 `Passed`/`Skipped`가 아닌 첫 문제.
- `persist_progress` = `save_progress` + `spawn_auto_push`. CLI `Ctx::save`, TUI 저장이 이 경로를 쓴다.
- `reset`: `.tokio-exercises/backups/<id>_<unix_secs>.rs`로 백업 후 `fs::read`+`fs::write`로 템플릿 복원. **`fs::copy` 금지**(macOS mtime 보존 → Cargo가 정답 artifact를 fresh로 착각). `reset --all`은 전체 백업·복원·진행도 초기화.
- 진행도 손상 시 `.corrupt-<ts>.json`으로 옮기고 경고. `check-all`로 Passed 복구 가능(시도/힌트 기록은 복구 안 됨).

## 5. 콘텐츠 파이프라인

**소스 오브 트루스**: `tools/packs/ch00.py` … `ch14.py`, `tools/packs/_base.py`, `tools/build_content.py`.

생성물(직접 편집 금지): `exercises/*/*/{Cargo.toml, exercise.toml, src/lib.rs, tests/grade.rs}`, `templates/<stem>.rs`, `templates/tests/<stem>.rs`, `solutions/<stem>.rs`, `wrong_solutions/<stem>.rs`, `lessons/<chapter_dir>.md`, `CURRICULUM.md`.

```bash
# 임시 복사본에서만 실행. 실제 작업 트리에서 실행하면 학습자 src/lib.rs가 사라진다!
python3 tools/build_content.py
cargo run -- verify
```

- 학습자가 풀이를 시작한 뒤 절대 생성기를 실제 트리에서 실행하지 마라. 콘텐츠 추가/수정은 임시 디렉터리에서 생성 후 **새 파일과 `CURRICULUM.md`만** 복사한다(Chapter 14 추가 때도 이 방식).
- `ex(...)` 필수 필드: `id, slug, title, difficulty, kind, time_minutes, objective, theory, apis, requirements, constraints, tests, stub, solution, wrong, test, hints, learned, why, compiler, runtime, mistakes, real_world`. 선택: `manual_review`, `docs`, `deps`.
- `hints` 정확히 3개(개념 → API/방향 → 구조), 정답 전체 노출 금지. `tests`는 테스트 소스의 `#[test]`/`#[tokio::test...]` 함수 이름과 정확히 일치.
- `stub`은 되도록 컴파일되어 테스트 실패. 의도적 Compile Fix만 컴파일 오류 허용. 컴파일 오류 초기 상태: 003, 014, 039, 040, 047. 그 외 초기 상태는 컴파일 후 실패(100은 `todo!()` panic).
- `wrong`은 clean failure(컴파일 오류 또는 테스트 실패, timeout 금지). 시간/동시성 테스트는 `start_paused = true`, `Barrier`/`Notify`/oneshot/채널, `timeout` 사용. 실제 sleep·스케줄링·고정 포트·외부 네트워크 금지. Chapter 14 WebSocket은 `127.0.0.1:0` 로컬 mock + 5초 outer timeout.
- `manual_review`가 있으면 `CODE REVIEW (자동 채점 외)`로 UI 표시.
- 생성 후 `cargo run -- verify <번호...>` → 전체 `cargo run -- verify` → `cargo test`.
- 특수 처리: Exercise 100 Wrong은 `solutions/100`에서 `send().await`→`try_send` 치환(`ch13.py` 하단 `SOLUTION_100`/`WRONG_100`, assertion 있음). Exercise 008 테스트 이름은 import 이름과 겹치지 않게 `counts_with_threads`. Exercise 038은 `-> impl Future`에 `todo!()` 대신 `std::future::ready`.
- **의존성**: workspace deps는 `tokio(full,test-util)`, `tokio-util(rt,codec)`, `tokio-tungstenite 0.30`, `futures-util 0.3`, `bytes`, `serde(derive)`, `serde_json`. 문제별 추가 의존성은 pack `deps=[...]` → `cargo_toml`이 `{dep}.workspace = true` 추가(101~105만 해당). workspace 의존성 변경 시 `Cargo.toml [workspace.dependencies]`와 `src/runner.rs::staged_manifest`를 함께 맞춰야 `verify` 통과. `tokio-stream`은 사용하지 않는다(Stream은 futures-util).
- 테스트 함수 이름 충돌(import 이름과 동일) 시 E0255. `verify` 실패 excerpt는 앞 12줄만 보여줄 수 있으니 staging에서 직접 확인.

## 6. Git 진행도 동기화 (`src/sync.rs`)

- `main` = 미해결 템플릿만(공용). `progress` = 개인 `.tokio-exercises/progress.json` + `exercises/*/*/src/lib.rs` 스냅샷.
- push: `.tokio-exercises/sync-worktree`에 `git worktree add --detach` 후 파일 복사 → `git add -f` → commit → `git push origin HEAD:refs/heads/progress` → 로컬 ref 갱신 → worktree 제거. 현재 브랜치/작업 트리는 그대로.
- pull: `git fetch origin progress` → `ls-tree`/`git show`로 progress.json과 소스만 추출 → 변경 파일만 `fs::write`(mtime 갱신) → 덮어쓴 로컬 파일은 `.tokio-exercises/backups/pull_<ms>_<pid>/`에 백업.
- freshness = `Progress.saved_at_ms`와 entry `updated_at` 최댓값. 자동 push는 로컬이 더 최신이고 활동이 있을 때만; 원격이 더 최신이면 건너뛴다. 자동 pull은 시작 시 원격이 더 최신일 때만.
- 설정 우선순위: `.tokio-exercises/sync.toml`(로컬 전용, git 무시, `sync --enable-auto`) → `tokio-exercises.toml [sync]`. **커밋되는 파일에 auto 플래그를 켜지 마라**(clone 수신자가 작성자 진행도를 자동 pull하지 않도록). 현재 repo의 `tokio-exercises.toml`은 `branch = "progress"`만 가진다.
- `persist_progress` → `spawn_auto_push`가 `tokio-exercises sync --auto-push --quiet`를 detached child로 실행(`TOKIO_EXERCISES_ROOT`/`TOKIO_EXERCISES_SYNC_CHILD=1`, stdout/stderr null). `TOKIO_EXERCISES_NO_SYNC=1`로 비활성화 가능.
- `.tokio-exercises/sync.lock`(stale 120초)으로 push/pull 직렬화. 오프라인/권한 오류 시 자동 경로는 조용히 건너뛴다(수동 `sync`는 오류 출력, `--quiet` 제외). `sync --pull`/`--push`는 강제. `sync`(auto)는 최신 쪽 기준.
- 테스트: 임시 bare repo로 push→pull 왕복, newer-remote auto-push skip 검증. 실제 작업 트리에서 자동 동기화 테스트를 돌리지 마라.

## 7. 검증 명령과 QA

```bash
cargo test                                 # CLI/유틸/sync 단위 테스트 (현재 17개)
cargo run -- verify                        # 전체 약 5분, staging 사용
cargo run -- verify 001 050 100 107        # 일부
cargo run -- check-all                     # workspace 전체 재채점(초기 0/107)
cargo run -- check 001                     # 학습자 관점(진행도 수정)
```

수동 QA 체크리스트(콘텐츠/CLI 수정 후):

- [ ] (임시 복사본에서) `python3 tools/build_content.py` → 107문제/346테스트
- [ ] `cargo test` 통과, `cargo run -- verify` 107/107
- [ ] 깨끗한 상태 `check 001` → 의도한 실패 + `in_progress`
- [ ] 정답 복사 → `check 001` 통과 + 해설. 통과 후 수정 → `Needs Review`
- [ ] `reset 001` → 백업 생성, 템플릿 복원, 즉시 `check 001` 실패(stale 캐시 아님)
- [ ] `hint 001`, `hint 001 2`, `hint current 2`, `goto 001`
- [ ] `watch 001` 초기 채점 → 저장 시 재채점 → 통과 시 다음 문제 자동 이동. 인자 없는 `watch` 시작 위치
- [ ] TUI(`h`, `Esc`, `l`, `Esc`, `c`, `q`, `e` 후 자동 재채점), 비TTY `printf 'h\nq\n' | cargo run`
- [ ] `sync --push`/`--pull`/auto 동작(임시 bare repo 또는 temp clone에서)
- [ ] 마무리 후 학습자 진행도/`src/lib.rs` 오염 여부 확인

## 8. 프로젝트 구조

```text
tokiolings/
├── Cargo.toml / Cargo.lock / tokio-exercises.toml
├── README.md (학습자용) / AGENTS.md (이 문서) / CURRICULUM.md / PROMPT.md
├── src/ (CLI·TUI·runner·state·sync·ui·model·verify)
├── exercises/<chapter>/<id>_<slug>/{Cargo.toml, exercise.toml, src/lib.rs, tests/grade.rs}
├── templates/<stem>.rs, templates/tests/<stem>.rs
├── solutions/<stem>.rs, wrong_solutions/<stem>.rs
├── lessons/<chapter_dir>.md
├── tools/build_content.py, tools/packs/{_base.py, __init__.py, ch00.py..ch14.py}
└── .tokio-exercises/ (진행도·백업·staging·sync.toml·lock, git 무시)
```

## 9. 알려진 한계와 다음 후보

- TUI는 crossterm 직접 구현(마우스/검색/문법 강조 없음). 자동 재채점은 `Exercise` view에서만 해시 폴링(에디터 종료 후엔 즉시 채점).
- `verify`는 Reference를 2회 실행한다. 전체 약 5분 소요. Windows는 process-group kill/termios 미지원.
- `progress` 브랜치에는 개인 풀이가 들어간다(공개 repo). 다른 사람은 `main`만 clone하거나 fork해 사용하며, 자동 동기화는 clone별 opt-in이다.
- 프로젝트/바이너리명은 기존 `tokio-exercises` 유지(`tokiolings`는 저장소 이름). watch는 통과 시 자동 이동(학습자 요청에 따른 의도적 동작). 정식 Quiz는 2~4모듈마다 넣지 않고 Chapter 14에 107 Integration Quiz 1개만 둠.
- 다음 후보: WebSocket 재연결/backoff + CancellationToken, Stream `merge`/`throttle` 멀티 거래소 병합, 토큰 버킷 rate limiter, Linux 전체 verify/TUI 재검증.
- 추가 챕터/문제는 `packs` 모듈 추가 → `packs/__init__.py` `_MODULES` 등록 → 3자리 연속 id 유지 → `verify` 100%. 문서 언어: README/AGENTS/lessons/메타/힌트/해설은 한국어, 코드/식별자는 영어.
