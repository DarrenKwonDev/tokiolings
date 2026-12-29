# AGENTS.md — Tokio Exercises

이 문서는 이 저장소를 이어서 작업하는 **에이전트/개발자**를 위한 안내서다. 사람 학습자를 위한 사용법은 `README.md`, 커리큘럼 개요는 `CURRICULUM.md`를 본다.

---

## 1. 프로젝트 한 줄 요약

Tokio/async Rust를 Rustlings 스타일로 배우는 로컬 실습 프로젝트. 총 **107문제**, **15챕터**, **346개 자동 채점 테스트**. 학습자 파일은 `exercises/<chapter>/<id>_<slug>/src/lib.rs`, 채점 테스트는 `templates/tests/<id>_<slug>.rs`, 정답은 `solutions/`, 대표 오답은 `wrong_solutions/`.

현재 최종 검증 상태(마지막 `cargo run -- verify` 기준): **107/107 문제 통과**, metadata 107/107, initial 107/107, reference run1 107/107, reference run2 107/107, wrong 107/107, 총 테스트 346. Chapter 14(101~107)는 StreamExt, `tokio-tungstenite` WebSocket, 실시간 JSON 시세 구독, start_paused 테스트, Integration Quiz를 다룬다.

---

## 2. 에이전트의 교육 역할 (학습자를 도울 때 반드시 준수)

이 프로젝트의 대화형 사용 맥락에서 너는 개발자이자 **튜터**다.

- 학습자가 작성해야 할 코드를 대신 작성하지 마라.
- 학습자가 질문하면 현재 작성한 코드를 먼저 확인하라.
- 질문에 해당하는 개념을 우선 설명하라.
- 정답 전체를 불필요하게 먼저 제공하지 마라.
- 컴파일 에러는 원인을 이해하도록 설명하라.
- 사용자가 **명시적으로** 정답 구현을 요청하면 제공해도 된다. (`solution` 명령도 명시적 요청으로만 동작한다.)
- 이미 통과한 코드에 대해 더 나은 Rust 관용구가 있다면 설명하라.
- 테스트 통과와 좋은 구현을 구분하여 리뷰하라. 자동 테스트가 구현 방식을 검증하지 못하는 항목은 `CODE REVIEW (자동 채점 외)`로 분리되어 있으며, 이를 자동 검증했다고 말하지 마라.
- 성능, 소유권, 복사 비용, 메모리 할당 질문에는 구체적으로 답하라.
- 스레드(OS thread), 태스크(Tokio task), Future를 혼동하지 않도록 설명하라.
- API의 보장 사항과 구현 세부 사항을 구분하라.
- 답변은 한국어로 하되 기술 용어는 영어 원어를 병기하라. 코드/변수/함수명은 영어로 작성하라.
- 아부하거나 과장하지 말고 객관적으로 답하라.

학습자 작업 파일(`src/lib.rs`)과 진행도(`.tokio-exercises/progress.json`)를 검증/설명 목적으로 덮어쓰지 마라. 정답 확인은 `solutions/`를 읽거나 `cargo run -- solution <id>`를 사용한다.

---

## 3. 아키텍처

### CLI (`src/`)

| 파일 | 역할 |
|---|---|
| `main.rs` | `cli::run()` 호출, 종료 코드 전달 |
| `cli.rs` | 명령 파싱, `check`/`run`/`check-all`/`hint`/`watch`/`reset`/`skip`/`solution`/`edit`/`lesson` 구현, 줄 단위 REPL |
| `tui.rs` | crossterm alternate-screen TUI, 키 처리, 에디터 연동, 해시 기반 자동 재채점 |
| `runner.rs` | workspace 패키지 및 staging crate 컴파일, 테스트 실행 파일 직접 실행, timeout/process-group kill, 테스트 결과 파싱 |
| `state.rs` | 진행도 상태 전이, `Needs Review` 감지, `next_target` 순환 탐색, JSON 저장/손상 백업 |
| `content.rs` | 프로젝트 루트 탐색, `exercise.toml` 로딩, FNV-1a 해시, 테스트 함수 이름 추출 |
| `ui.rs` | 화면 라인 생성, 한글 폭/줄바꿈 처리, 진행 바, 목록/힌트/해설 렌더링 |
| `model.rs` | 직렬화/역직렬화 모델 (`Exercise`, `Progress`, `Status`, …) |
| `verify.rs` | `verify` 명령. staging에서 메타/초기/정답 2회/오답 검증 |

### 실행/채점 흐름

1. `load_ctx`가 루트·문제 메타·진행도를 로드하고 `sync_reviews`로 Passed 문제의 소스 해시 변화를 `Needs Review`에 반영한다.
2. `check`: `cargo test -p tokio-exercises-<id> --no-run --message-format=json`으로 테스트 실행 파일을 찾은 뒤, 그 실행 파일을 `--test-threads=1`로 직접 실행한다. 컴파일/실행 각각 별도 프로세스 그룹 + wall-clock timeout(컴파일 300초, 실행 10초)이 적용된다.
3. `apply_check`가 `attempts`, `last_tests`, `last_result`, `status`, `source_hash`를 갱신한다. 통과 시에만 `source_hash`를 저장한다.
4. `verify`: `.tokio-exercises/staging`에 `verify-staged` crate를 만들고 `[lib] path`와 `[[test]] path`를 `templates/`/`solutions/`/`wrong_solutions/` 파일로 바꿔치며 `target/verify`를 공유 target으로 사용한다. 학습자 파일과 진행도는 건드리지 않는다.

### 문제 패키지 구조

각 문제는 workspace member다.

```toml
[package]
name = "tokio-exercises-001"
...
[lib]
name = "exercise"
[[test]]
name = "grade"
path = "../../../templates/tests/001_thread_spawn.rs"
```

- 모든 문제의 라이브러리 이름이 `exercise`라서 테스트는 `use exercise::*;`로 동일하게 동작한다.
- `tests/grade.rs`는 **열람용 사본**이다. Cargo의 실제 테스트 타깃은 `templates/tests/...`를 가리킨다. 따라서 사본을 수정해도 채점에 영향이 없고, `reset`이 사본을 복원한다.
- Workspace `default-members = ["."]`라서 루트에서 `cargo test`는 CLI 단위 테스트만 실행한다. 문제 테스트는 CLI/`verify`가 패키지별로 실행한다.

---

## 4. 콘텐츠 파이프라인 (매우 중요)

**소스 오브 트루스**: `tools/packs/ch00.py` … `tools/packs/ch13.py`, 공통 헬퍼 `tools/packs/_base.py`, `tools/build_content.py`.

생성물(직접 편집하지 말 것):

- `exercises/*/*/{Cargo.toml, exercise.toml, src/lib.rs, tests/grade.rs}`
- `templates/<id>_<slug>.rs`, `templates/tests/<id>_<slug>.rs`
- `solutions/<id>_<slug>.rs`, `wrong_solutions/<id>_<slug>.rs`
- `lessons/<chapter_dir>.md`, `CURRICULUM.md`

```bash
python3 tools/build_content.py
cargo run -- verify
```

> **경고**: 생성기는 `exercises/`, `templates/`, `solutions/`, `wrong_solutions/`, `lessons/`를 지우고 다시 만든다. **학습자가 풀이를 시작한 뒤에는 절대 실행하지 마라.** 사람 학습자의 `src/lib.rs`와 진행도가 사라진다. 콘텐츠 수정은 학습 시작 전에만 하거나, 별도 브랜치/복사본에서 생성 후 학습자 파일과 충돌하지 않는 부분만 반영하라. Chapter 14 추가 때도 임시 디렉터리에서 생성해 새 파일(101~107)과 `CURRICULUM.md`만 복사했다.

### 문제를 추가/수정하는 방법

1. `tools/packs/chNN.py`의 해당 `ex(...)`를 수정한다.
2. 필수 필드: `id, slug, title, difficulty, kind, time_minutes, objective, theory, apis, requirements, constraints, tests, stub, solution, wrong, test, hints, learned, why, compiler, runtime, mistakes, real_world`. 선택: `manual_review`, `docs`(없으면 챕터 기본 문서 사용).
3. `hints`는 정확히 3개. 정답 전체를 노출하지 말고 개념 → API → 절차 순으로 구성한다.
4. `tests` 목록은 `test` 소스의 `#[test]`/`#[tokio::test...]` 함수 이름과 **정확히 일치**해야 한다(verify가 검사).
5. `stub`은 가능하면 컴파일되어 테스트 실패로 이어지게 한다. 의도적 Compile Fix 유형만 컴파일 오류를 허용한다. `stub`은 생성기가 자동으로 `//!` 헤더를 붙인다.
6. Solution/Wrong/Test는 완전한 Rust 파일 내용이다(헤더 주석은 생성기가 붙임). `wrong`은 verify에서 **clean failure**(컴파일 오류 또는 테스트 실패, timeout 아님)를 내야 한다.
7. 시간/동시성 테스트는 `start_paused = true`, `Barrier`/`Notify`/oneshot/채널, `tokio::time::timeout`을 사용한다. 실제 sleep의 미세 오차, OS 스케줄링 순서, 특정 워커 스레드, 고정 포트, 외부 네트워크에 의존하지 마라.
8. `wrong`이 Pending/무한 대기로 timeout 되는 것은 clean failure로 인정되지 않는다. 테스트가 timeout으로만 Wrong을 잡으면 테스트를 개선하라.
9. 메타에 `manual_review`가 있다면 `CODE REVIEW (자동 채점 외)`로 UI에 표시된다. 자동 테스트가 구현 방식을 검증하지 못하는 경우 반드시 여기에 적고, 자동 검증했다고 주장하지 마라.
10. 생성 후 `cargo run -- verify <수정한 번호...>` → 전체 `cargo run -- verify` → `cargo test`.

### 생성기가 하는 특수 처리

- Exercise 100의 Wrong Solution은 `solutions/100...` 코드에서 backpressure 부분(`send().await`)을 `try_send`로 바꾸고 producer의 `yield_now`를 제거해 파생된다(`ch13.py` 하단의 `SOLUTION_100`, `WRONG_100`). 문자열 치환 assertion이 걸려 있으므로 solution 코드를 수정하면 치환 블록도 함께 맞춰야 한다.
- **의존성 필드**: 일부 문제(101~105)만 추가 workspace 의존성(`futures-util`, `tokio-tungstenite`, `serde`, `serde_json`)을 쓴다. pack에서 `deps=[...]`로 지정하며 `build_content.py::cargo_toml`이 `{dep}.workspace = true`를 붙인다. workspace 의존성을 추가/변경하면 `Cargo.toml`의 `[workspace.dependencies]`와 `src/runner.rs::staged_manifest`를 함께 맞춰야 `verify`가 통과한다. 참고로 107의 통합 퀴즈는 tokio만 사용하고 `tokio-stream` 크레이트는 사용하지 않는다.
- Exercise 003/008/026/032/045/087/099/100 등은 초기 구현이 컴파일 오류를 내거나 테스트가 함수 이름과 충돌하지 않도록 특별히 조정된 이력이 있다. 생성기 수정 후 반드시 verify로 초기 상태가 **의도한 이유로** 실패하는지 확인하라.

---

## 5. 진행도/상태 계약

`src/model.rs`의 `Status`: `NotStarted`, `InProgress`, `Passed`, `NeedsReview`, `Skipped`.

- `apply_check`:
  - 통과 → `Passed`, `source_hash = Some(current_hash)`, 최초 통과 시 `completed_at = Some(now_secs())`
  - 실패 → `source_hash`가 있으면 `NeedsReview`, 없으면 `InProgress` (Skipped였다가 실패해도 `InProgress`)
- `solution_viewed`: `solution` 명령 실행 시 `mark_solution_viewed`로 기록된다. `list`에서 문제 제목 뒤 `*`로 표시되고 `status`에 개수가 나온다. `reset` 시 초기화된다. 기존 `progress.json`은 `#[serde(default)]`로 호환된다.
- `sync_reviews`: `Passed`인데 현재 해시가 저장 해시와 다르면 `NeedsReview`; `NeedsReview`인데 현재 해시가 저장 해시와 같으면 `Passed`로 복원.
- `next_target`: 현재 문제 다음(또는 이전)부터 순환하며 `Passed`/`Skipped`가 아닌 첫 문제를 반환. 전부 완료면 `None`.
- `reset`은 반드시 `.tokio-exercises/backups/<id>_<unix_secs>.rs`로 백업하고, 템플릿 복원은 `fs::read` + `fs::write`로 한다. **`fs::copy`를 쓰면 macOS에서 템플릿의 오래된 mtime이 보존되어 Cargo가 이전에 컴파일한 정답 artifact를 fresh로 착각하는 버그가 재발한다.**
- `Progress.saved_at_ms`는 `save_progress`가 매 저장 시 갱신한다(원본 객체는 건드리지 않고 클론에 기록). git sync의 freshness 비교에 쓰인다.
- `check-all`은 손상된 진행도에서 Passed 상태를 복구하는 수단이다. `attempts`/`hints_used`는 복구되지 않는다.
- 진행도 파일이 깨지면 `.corrupt-<ts>.json`으로 옮기고 경고한다.

---

## 6. 테스트/검증 명령

```bash
cargo test                                # CLI 자체 테스트 (현재 12개)
cargo run -- verify                       # 전체: 메타/초기/정답×2/오답, 약 5분
cargo run -- verify 001 050 100           # 일부
cargo run -- check 001                    # 학습자 관점 채점 (진행도 수정)
cargo run -- check-all                    # 전체 workspace 패키지 채점 (초기 상태면 0/107, 약 1~2분)
```

검증 시 staging은 `target/verify`를 사용하고, workspace 채점은 `target/`을 사용한다. `verify`는 `templates/`와 `solutions/`를 직접 컴파일하므로 `exercises/*/src/lib.rs`의 학습자 수정 여부와 무관하다.

### 수동 QA 체크리스트 (콘텐츠/CLI 수정 후)

- [ ] `python3 tools/build_content.py`가 오류 없이 107문제/346테스트 생성 (단, 임시 복사본에서 실행해 학습자 파일을 보호)
- [ ] `cargo test` 통과
- [ ] `cargo run -- verify` 107/107
- [ ] 깨끗한 상태에서 `cargo run -- check 001`이 의도한 실패 + 진행도 `in_progress`
- [ ] `solutions/001...`을 문제 파일에 복사 → `check 001` 통과 + `Passed` + 해설 출력
- [ ] 통과 후 파일 수정 → `list`/`status`에서 `Needs Review` 표시, `check` 실패 시 유지
- [ ] `reset 001` → 백업 생성, 템플릿 복원, 즉시 `check 001`이 다시 실패(캐시 stale 아님)
- [ ] `hint 001`, `hint 001 2`, `hint current 2`가 올바른 문제/레벨 표시
- [ ] `watch 001`이 초기 채점 후 파일 변경 시 자동 재채점하고, 통과하면 다음 미해결 문제로 자동 이동해 새 파일을 감시
- [ ] 인자 없는 `watch`가 현재 미해결 문제(없으면 다음 미해결 문제)에서 시작
- [ ] TTY에서 `cargo run` TUI: `h`, `Esc`, `l`, `Esc`, `c`, `q`, `e` 편집 후 자동 재채점
- [ ] 비TTY `printf 'h\nq\n' | cargo run` 줄 단위 모드
- [ ] 마무리 후 `.tokio-exercises/` 삭제(학습자에게 깨끗한 초기 상태 제공), 모든 `src/lib.rs`가 `templates/`와 동일한지 확인

---

## 7. 알려진 함정/주의사항

- **mtime과 Cargo 캐시**: 템플릿 복원 시 `fs::copy` 금지(위 5절 참고). 과거 이 버그로 `reset` 후 정답 artifact가 재사용되는 문제가 있었다.
- **compile-fix 초기 상태**: 003(move closure), 014(Future 재사용), 039(`'static`), 040(Send bound), 047(동기 임계 영역 캡슐화)은 초기 코드가 의도적으로 컴파일되지 않는다. 그 외 문제의 초기 상태는 컴파일되어 테스트 실패로 이어지는 것이 정상이다(100은 `todo!()` panic).
- **테스트 함수 이름 충돌**: 테스트에서 `use exercise::foo;`로 가져온 이름과 `#[test] fn foo`가 같으면 E0255로 컴파일 실패한다(Exercise 008에서 `counts_with_threads`로 회피). 테스트 함수 이름을 지을 때 import 이름과 겹치지 않게 하라.
- **`todo!()`와 `impl Future` 반환**: `-> impl Future` 함수에서 `todo!()`를 바로 쓰면 `!`가 Future가 아니라 컴파일 오류가 난다. 초기 placeholder는 `std::future::ready(text)`처럼 구체 Future를 반환하게 하라(Exercise 038).
- **macOS `std::fs::copy`는 mtime을 보존**한다. 백업 목적이 아니라면 `fs::write`를 사용하라.
- **`verify` excerpt**: Reference 실패 시 앞 12줄만 보여주므로 경고가 많으면 실제 오류가 잘릴 수 있다. `.tokio-exercises/staging`에서 직접 `cargo test`로 확인하거나 경고를 제거하라.
- **TUI 자동 재채점**: `Exercise` view에서만 해시 폴링. `Review`/`Hint`/`List`에서는 감시하지 않으며, 에디터 종료 후에는 항상 즉시 채점한다. 채점 중 파일이 바뀌면 다음 틱에 다시 채점될 수 있다.
- **`hint <숫자>`**: 단일 숫자는 문제 번호로 해석한다(001~107이 모두 존재하므로). 레벨 지정은 `hint <id> <level>` 또는 `hint current <level>`.
- **`goto <id>`**: 통과한 문제를 포함해 특정 문제로 `progress.current`를 옮긴다(복습용). 인자가 없으면 사용법 오류다.
- **`tokio-stream` 미사용**: Stream 학습은 `futures_util::StreamExt`로 하고, `tokio-stream`은 workspace 의존성에 넣지 않는다(cargo unused workspace dependency 경고 방지).
- **git 진행도 동기화 (`src/sync.rs`)**:
  - `main`은 미해결 템플릿만 유지하고, 개인 `.tokio-exercises/progress.json` + `exercises/*/*/src/lib.rs`는 `progress` 브랜치에 스냅샷한다. `git worktree`를 `.tokio-exercises/sync-worktree`에 임시 생성해 커밋/push하며 작업 트리의 현재 브랜치는 바꾸지 않는다.
  - `persist_progress`(state.rs)가 저장 후 `spawn_auto_push`로 `tokio-exercises sync --auto-push --quiet` 자식을 띄운다. `auto_push`/`auto_pull`은 `.tokio-exercises/sync.toml`(git 무시, `sync --enable-auto`) 또는 `tokio-exercises.toml [sync]`에서 읽는다. **clone 수신자가 자동 설정을 상속하지 않도록 프로젝트 커밋 파일에는 auto 플래그를 켜지 않는다.**
  - `watch`/대화형 시작 시 `auto_pull_on_start`가 원격 `progress`가 더 최신이면 pull한다. freshness는 `Progress.saved_at_ms`(save 시 자동 기록)와 per-entry `updated_at` 최댓값으로 비교한다.
  - pull은 덮어쓸 로컬 파일을 `.tokio-exercises/backups/pull_<ms>_<pid>/`에 백업하고, 변경된 소스만 `fs::write`로 복원해 mtime/Cargo 캐시를 갱신한다. push/pull은 `.tokio-exercises/sync.lock`으로 직렬화하며 오프라인/권한 오류 시 자동 경로는 조용히 건너뛴다.
  - `auto_push` 테스트는 임시 bare repo를 만들어 push→pull 왕복과 newer-remote skip을 검증한다(`cargo test`). 진행도 오염을 막기 위해 자동 동기화 테스트는 실제 작업 트리에서 실행하지 않는다.
- **`run` vs `check`**: `run`은 `--nocapture` 테스트 실행만 하고 진행도를 갱신하지 않는다. `check`만 `attempts`/`last_tests`/status를 갱신한다.
- **`watch`는 통과 시 자동으로 다음 문제로 이동한다**: 파일 저장마다 자동 채점하고, 통과하면 `progress.current`를 다음 미해결 문제로 옮겨 그 파일을 감시한다. 모든 문제를 통과하면 종료된다. watch 화면은 `ui.rs::build_watch_lines`의 최소 버전이며(제목·진행도·파일 OSC 8 링크·PASS/FAIL·실패 시 출력만, 화면에는 한 번에 한 문제), 전체 해설은 `check`/TUI에서 본다. 테스트/자동화에서는 프로세스 그룹을 kill해야 한다.
- **의존성 버전**: workspace는 `tokio = { features = ["full", "test-util"] }`, `tokio-util = { features = ["rt", "codec"] }`, `tokio-tungstenite = "0.30"`, `futures-util = "0.3"`, `bytes`, `serde`(derive), `serde_json`. staging manifest도 같은 의존성을 사용한다. 의존성을 바꾸면 `runner.rs::staged_manifest`도 함께 바꿔야 한다. 101~105만 `deps`로 추가 의존성을 받는다.
- **문서 언어**: README/AGENTS/lessons/메타/힌트/해설은 한국어, 코드/식별자는 영어. 기술 용어는 영어 원어 병기.

---

## 8. 다음 작업 후보

- TUI 출력 화면 내 검색/줄 번호 표시, 테마 개선(선택)
- Linux에서의 전체 `verify`/TUI 재검증
- Windows 지원이 필요하면 process-group kill과 terminal raw mode 처리 추가
- 추가 챕터/문제를 넣을 경우 `packs`에 새 모듈을 추가하고 `packs/__init__.py`의 `_MODULES`에 등록, `id`를 3자리 연속 번호로 유지, `verify` 100% 확인
- Chapter 14(Streams, WebSocket & Async Testing) 후속 확장 후보: WebSocket 재연결/backoff를 실제 소켓과 cancellation token으로 조합, Stream `merge`/`throttle` 기반 멀티 거래소 시세 병합, 토큰 버킷 rate limiter
- Master Prompt(PROMPT.md)에서 의도적으로 채택하지 않은 것: 프로젝트명 `tokiolings` 전면 리네임(기존 경로/환경변수/패키지 호환성), watch의 수동 `next` 대기(학습자가 자동 이동을 명시적으로 요청), 2~4모듈마다 정식 Quiz 삽입(Chapter 14에 107 Integration Quiz 1개만 추가)
