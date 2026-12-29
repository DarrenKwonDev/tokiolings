# Tokio Exercises

Rust의 비동기 프로그래밍과 Tokio 런타임을 **직접 구현하고, 실행하고, 깨지고, 고치면서** 배우는 개인용 실습 프로젝트다. Rustlings / 100 Exercises to Learn Rust 스타일의 터미널 학습 루프를 Tokio에 맞게 새로 구성했다. 총 **107문제**, **15개 챕터**, **346개 자동 채점 테스트**로 이루어져 있다. Chapter 13은 mock 트레이딩 시스템 Capstone, Chapter 14는 Stream · WebSocket · 실시간 시세 구독 · 비동기 테스트 · Integration Quiz다.

- 학습자 작성 코드: `exercises/<chapter>/<exercise>/src/lib.rs`
- 채점 테스트: `templates/tests/<id>_<slug>.rs` (문제 폴더의 `tests/grade.rs`는 열람용 사본)
- Reference Solution: `solutions/<id>_<slug>.rs`
- 대표 오답(검증용): `wrong_solutions/<id>_<slug>.rs`
- 진행도: `.tokio-exercises/progress.json`
- 커리큘럼 개요: [`CURRICULUM.md`](CURRICULUM.md)
- 후속 에이전트/개발자 지침: [`AGENTS.md`](AGENTS.md)

---

## 1. 요구사항 및 설치

- Rust stable (rustc **1.85+**; 개발 환경은 1.100.1에서 검증)
- Cargo
- macOS 또는 Linux (터미널 TUI는 crossterm 사용, Unix process group 기반 timeout/kill 사용)
- 외부 인터넷이나 실제 거래소 API는 학습/채점에 필요하지 않다. 최초 의존성 다운로드만 필요하다.

```bash
cd tokio-exercises
cargo build                      # CLI 빌드 + 의존성 다운로드
cargo fetch                      # (선택) 이후 오프라인 실행을 위한 의존성 캐시
cargo test                       # 채점기 자체(CLI) 단위 테스트
cargo run -- verify              # (개발자용) 전체 문제 검증, 약 5분
cargo run                        # 학습 시작 (TTY에서는 TUI, 비TTY에서는 줄 단위 모드)
```

설치 후 `tokio-exercises` 명령으로도 쓸 수 있다.

```bash
cargo install --path . --locked
cd /path/to/tokio-exercises
tokio-exercises
# 또는 어디서든:
TOKIO_EXERCISES_ROOT=/path/to/tokio-exercises tokio-exercises list
```

바이너리는 ① `TOKIO_EXERCISES_ROOT`, ② 현재 디렉터리와 상위 디렉터리의 `tokio-exercises.toml`, ③ 빌드 당시 소스 경로 순으로 프로젝트 루트를 찾는다.

### 오프라인 실행

한 번 `cargo fetch`와 `cargo build`를 끝내면 의존성은 로컬 Cargo 캐시에 있다. 이후 문제 채점은 `Cargo.lock`에 고정된 버전만 사용하므로 네트워크 없이 동작한다. 엄격한 오프라인이 필요하면 프로젝트의 `.cargo/config.toml`에 다음을 추가하면 된다.

```toml
[net]
offline = true
```

---

## 2. 학습 시작

```bash
cargo run                          # 또는 설치 후 tokio-exercises
cargo run -- next                  # 첫 미해결 문제로 이동
cargo run -- hint                  # 현재 문제의 다음 힌트 공개
cargo run -- check                 # 현재 문제 채점
```

처음에는 `cargo run -- next` 또는 그냥 `cargo run`을 실행하고, 표시된 파일을 열어 `// TODO` / `todo!()` / 의도적 컴파일 오류를 고치면 된다.

```bash
# 예: Vim/Neovim 사용 시
nvim exercises/00_concurrency_foundations/001_thread_spawn/src/lib.rs
cargo run -- check 001
```

문제 번호는 `1`, `001` 모두 허용한다. 번호를 생략하면 현재 문제를 사용한다.

### 학습 루프

1. `cargo run`으로 문제 화면 확인 (목표·요구사항·제약·테스트 목록)
2. `cargo run -- hint`로 필요한 만큼만 힌트 확인
3. 에디터에서 `src/lib.rs` 수정
4. `cargo run -- check` 또는 TUI에서 `c` — 컴파일 + 테스트 + 진행도 갱신
5. 실패하면 OUTPUT의 컴파일러 원문/테스트 출력을 읽고 수정
6. 통과하면 AFTER SOLUTION 해설을 읽고 `next`

`run`은 채점 없이 테스트를 `--nocapture`로 실행해 출력을 보여준다. `check`는 채점 결과를 진행도에 기록한다.

---

### rustlings 스타일 자동 감시 모드 (`watch`)

터미널 한쪽에 아래를 띄워 두고, 다른 창(또는 같은 터미널의 helix)에서 문제 파일만 편집하면 된다.

```bash
cargo run -- watch
```

- 현재 미해결 문제를 감시하다가 파일을 저장할 때마다 자동으로 컴파일 + 테스트한다.
- 화면은 최소한만 유지한다(한 번에 문제 하나): 문제 번호·제목·진행도, 수정할 파일 링크(OSC 8 하이퍼링크, 터미널에서 Cmd/Ctrl+클릭), PASS/FAIL 배지, 실패 시에만 컴파일러/테스트 출력. 목표·요구사항·이론·테스트 목록·해설은 문제 파일의 doc comment, `check`/TUI, 또는 LLM에 맡긴다.
- 통과하면 화면을 지우고 `✓ Exercise 003 통과` 배너와 함께 **다음 미해결 문제 화면 하나만** 보여주며 그 파일을 감시하기 시작한다. 전체 AFTER SOLUTION 해설은 `cargo run -- check <번호>`로 확인한다.
- 새 문제로 넘어간 직후에는 아직 채점하지 않고 첫 저장을 기다린다. 문제를 다 풀면 종료된다.
- 힌트는 다른 터미널에서 `cargo run -- hint`로 확인하면 된다.
- 특정 문제부터 보고 싶으면 `cargo run -- watch 023`처럼 번호를 줄 수 있다.

### GitHub에서 받아 쓰기 + 진행도 자동 저장 (`sync`)

저장소: <https://github.com/DarrenKwonDev/tokiolings>

- **`main` 브랜치**: 모든 문제가 미해결 템플릿 상태인 공용 버전. 다른 사람은 `git clone` 후 그대로 학습을 시작하면 된다. (이 저장소의 `main`에는 개인 풀이가 섞이지 않는다.)
- **`progress` 브랜치**: 개인 진행도(`.tokio-exercises/progress.json`)와 학습자가 수정한 `exercises/*/*/src/lib.rs` 스냅샷. `main`은 그대로 두고 별도 브랜치에만 저장한다.

```bash
git clone https://github.com/DarrenKwonDev/tokiolings.git
cd tokiolings
cargo build

# 다른 컴퓨터에서 이어서 하기 (1회): 원격 progress에서 진행도/소스 복원 + 자동 동기화 켜기
cargo run -- sync          # 최신 쪽 기준(원격이 더 최신이면 pull, 로컬이 더 최신이면 push)
cargo run -- sync --pull   # 원격 progress 강제 복원 (로컬 파일은 backups/pull_*에 백업)
cargo run -- sync --push   # 로컬 진행도/소스를 원격 progress에 강제 저장
cargo run -- sync --enable-auto   # 이 clone에서 자동 저장/복원 켜기 (로컬 전용)

# 이후에는 watch만 실행하면 된다. 시작 시 원격이 더 최신이면 자동 복원, 저장 시 자동 push.
cargo run -- watch
```

- `sync --enable-auto`를 켜면 **진행도가 저장될 때마다**(채점/힌트/스킵/정답 열람/리셋 등) 백그라운드 자식 프로세스가 `progress` 브랜치에 커밋 + push한다. `watch`/대화형 모드 시작 시에는 원격 `progress`가 더 최신이면 먼저 복원한다.
- 자동 동기화는 **clone마다 opt-in**이다(`.tokio-exercises/sync.toml`, git 무시). `main`의 설정만으로 남의 진행도를 끌어오지 않는다.
- 오프라인이거나 권한이 없으면 자동 push는 조용히 실패하고 로컬 진행도는 그대로 남는다. 다음 `cargo run -- sync` 또는 다음 저장에서 다시 시도한다.
- 다른 사람이 자기 진행도를 저장하려면 저장소를 fork한 뒤 `git remote set-url origin <자기 fork URL>`로 바꾸고 `sync --enable-auto`를 실행한다. 원본 저장소에는 push 권한이 없으므로 자동 push는 실패해도 무해하다.
- pull로 덮어쓰기 전 로컬 `progress.json`/소스 파일은 `.tokio-exercises/backups/pull_<시각>_<pid>/`에 백업된다.
- 동기화 충돌 방지를 위해 `.tokio-exercises/sync.lock`으로 push/pull을 직렬화한다.

## 3. CLI 명령어

| 명령 | 동작 |
|---|---|
| `cargo run` | 대화형 학습 모드. stdin/stdout이 TTY면 TUI, 아니면 줄 단위 모드 |
| `cargo run -- list` | 전체 챕터/문제 목록, 상태 표시, 챕터별 진행 바 |
| `cargo run -- status` | 전체/챕터별 진행도, 상태별 개수, 현재 문제, 총 시도 횟수 |
| `cargo run -- next` | 다음 미해결 문제(통과/건너뜀 제외)로 이동, 순환 탐색 |
| `cargo run -- prev` | 이전 미해결 문제로 이동 |
| `cargo run -- goto 042` | 특정 문제로 이동(통과한 문제 복습 포함). `goto 101`처럼 Chapter 14 문제도 가능 |
| `cargo run -- run 001` | 문제 실행 (테스트를 `--nocapture`로 실행, 채점/시도 횟수 기록 없음) |
| `cargo run -- check 001` | 문제 채점. 통과 시 AFTER SOLUTION 출력, 실패 시 full compiler/test 출력 |
| `cargo run -- check-all` | 전체 107문제 재채점. 진행도 파일 손상 후 Passed 상태 복구에 사용 |
| `cargo run -- hint 001` | 001의 다음 힌트 공개 (현재 문제 기준) |
| `cargo run -- hint 001 2` | 001의 Hint 2까지 공개 |
| `cargo run -- hint current 2` | 현재 문제의 Hint 2 공개 (`hint 2`는 문제 002로 해석됨) |
| `cargo run -- watch [001]` | rustlings 스타일 간결한 자동 감시 화면: 파일 링크·목표·테스트·출력만 표시, 파일 변경 시 자동 채점, 통과 시 다음 미해결 문제로 자동 이동. 종료는 Ctrl+C |
| `cargo run -- reset 001` | 001을 최초 상태로 복원. 현재 코드를 백업하고 진행 기록 초기화 |
| `cargo run -- reset --all` | 전체 문제 복원 + 전체 진행 기록 초기화 (각 문제 백업) |
| `cargo run -- skip 001` / `unskip 001` | 건너뜀(Skipped) 표시/해제 |
| `cargo run -- solution 001` | **명시적 요청**으로 Reference Solution 출력. 열람한 문제는 진행도에 `solution_viewed`로 기록되고 `list`에서 `*`로 표시됨 |
| `cargo run -- edit 001` | `$VISUAL`/`$EDITOR`(없으면 `vi`)로 문제 파일 열기 |
| `cargo run -- lesson 04` | 챕터 레슨 Markdown 출력 (`lesson 001`처럼 문제 번호도 가능) |
| `cargo run -- sync` | git `progress` 브랜치와 진행도 동기화(최신 쪽 반영) |
| `cargo run -- sync --pull` / `--push` | 원격에서 강제 복원 / 로컬을 원격에 강제 저장 |
| `cargo run -- sync --enable-auto` | 이 clone에서 진행도 자동 push/pull 활성화 (`.tokio-exercises/sync.toml`) |
| `cargo run -- verify [번호...]` | 개발자용 검증: 메타데이터, 초기 상태, 정답 2회, 대표 오답 |
| `cargo run -- help` | 도움말 |

종료 코드: `check`/`run`은 성공 시 0, 실패 시 1, 잘못된 명령/인자 또는 CLI 오류는 2. `check-all`은 재채점 자체가 완료되면 0.

### `hint` 인자 규칙

- 인자 없음: 현재 문제의 다음 힌트
- 숫자 하나: **문제 번호**로 해석 (모든 번호 001~107이 존재). 레벨을 지정하려면 `hint 12 2`처럼 두 인자를 주거나 `hint current 2` 사용
- 힌트 사용 단계는 진행도에 저장되며, 힌트를 봐도 통과하면 Passed로 인정된다. 정답 전체는 `solution` 명령 없이는 표시되지 않는다.

---

## 4. 대화형 TUI

`cargo run`을 TTY에서 실행하면 alternate screen 기반의 단순한 TUI가 열린다.

```text
Tokio Exercises    [██████░░░░░░░░░░░░░░]  30/100

04 - Runtime and Scheduling
Exercise 032 - Runtime direct & block_on
Difficulty  Intermediate  Type  Implementation  Time  ~7m
Status      In Progress (진행 중)  Attempts  2  Hints  1/3
File        exercises/04_runtime_and_scheduling/032_runtime_direct_block_on/src/lib.rs

OBJECTIVE ...
REQUIREMENTS ...
TESTS
  PASS  computes_expected_value
  FAIL  repeatable_calls
OUTPUT
  ...
THEORY / APIS / CODE REVIEW (자동 채점 외) / DOCS
```

- `j`/`k` 또는 `↑`/`↓`: 스크롤, `g`/`G`: 맨 위/맨 아래, `PgUp`/`PgDn`/Space: 페이지 단위
- `c`: 현재 문제 채점. 실패하면 OUTPUT 위치로 자동 스크롤. 통과하면 **AFTER SOLUTION** 화면으로 전환
- `r`: 채점 없이 실행 출력만 표시
- `h`: 힌트 공개. 힌트 화면에서 `h`를 다시 누르면 다음 힌트, `Esc`로 복귀
- `e`: `$VISUAL`/`$EDITOR`로 현재 파일 편집. 에디터 종료 후 **자동으로 재채점**
- 파일을 다른 창(Vim 등)에서 저장하면 TUI가 주기적으로 해시를 확인해 **자동 재채점**
- `n` / `p`: 다음 / 이전 미해결 문제
- `l`: 전체 목록 보기, 목록에서 `Esc`/`l`로 복귀. 목록에서도 `c`(현재 문제 채점), `n`/`p` 동작
- `i`: 현재 문제의 해설 화면 다시 보기 (통과했거나 채점 기록이 있을 때)
- `s`: 현재 문제를 건너뜀 처리하고 다음 미해결 문제로 이동
- `q`: 종료. `Ctrl+C`도 종료

TUI는 색을 최소화하고 키보드 중심으로 설계했다. Vim/Neovim/helix와 함께 쓸 때는 `e` 키로 편집하거나, 별도 터미널에서 `cargo run -- watch`를 띄워 두고 에디터에서 저장만 하는 방식을 권장한다(`watch`는 통과 시 다음 문제로 자동 이동한다).

### 비대화형/줄 단위 모드

stdin 또는 stdout이 TTY가 아니면 (`cargo run < script.txt` 등) 줄 단위 REPL로 동작한다. 명령은 `r`, `c`, `h`, `n`, `p`, `l`, `s`, `e`, `reset`, `status`, `solution`, `help`, `q` 등이며 `check 001`처럼 인자를 붙일 수 있다.

---

## 5. 진행도와 상태

`.tokio-exercises/progress.json`에 다음을 영속 저장한다.

- 현재 문제(`current`)
- 문제별 상태: `Not Started`, `In Progress`, `Passed`, `Needs Review`, `Skipped`
- 시도 횟수(`attempts`), 사용한 힌트 단계(`hints_used`)
- 최근 테스트별 통과 여부(`last_tests`), 최근 결과(`last_result`)
- 통과 시점의 소스 해시(`source_hash`)와 갱신 시각

동작 규칙:

- 첫 `check` 실패 → `In Progress`
- `check` 통과 → `Passed`, 현재 소스 해시 저장
- 통과 후 소스를 수정하면 다음 명령/TUI 로드 시 해시가 달라져 `Needs Review`로 바뀐다. 수정된 파일이 다시 통과하면 `Passed`로 돌아간다. `Passed`에서 실패하면 `Needs Review`.
- `Skipped`는 `next` 탐색에서 제외된다. 건너뛴 문제도 `check`로 통과하면 `Passed`가 된다.
- 테스트는 TODO 주석 제거 여부 같은 문자열 검사가 아니라 실제 컴파일/실행 결과로만 판정한다. 단, 동작만으로 구현 방식을 확인할 수 없는 항목은 각 문제의 `CODE REVIEW (자동 채점 외)`에 별도로 명시했다. 이 항목은 자동 검증했다고 표시하지 않는다.
- 진행도 파일이 손상되면 `.tokio-exercises/progress.corrupt-<timestamp>.json`으로 옮기고 경고 후 새로 시작한다. `cargo run -- check-all`로 전체를 다시 채점하면 통과 상태를 복원할 수 있다(시도 횟수/힌트 기록은 복구되지 않음).

### `reset`과 백업

`reset`은 현재 소스를 `.tokio-exercises/backups/<id>_<unix_secs>.rs`로 자동 백업한 뒤 템플릿 원본과 테스트 표시 사본을 복원하고 해당 문제의 진행 기록을 초기화한다. 사용자 코드가 사라지므로 반드시 백업 파일 경로를 출력한다. `reset --all`은 모든 문제를 백업·복원하고 전체 진행 기록을 초기화한다.

---

## 6. 채점 시스템

### 문제별 독립 컴파일

각 문제는 workspace member Cargo 패키지(`tokio-exercises-001` 등)이며 라이브러리 이름은 모두 `exercise`다. 채점은 `cargo test -p tokio-exercises-<id> --no-run`으로 해당 문제만 컴파일하고, 생성된 테스트 실행 파일을 직접 실행한다.

- 한 문제의 컴파일 오류가 다른 문제나 CLI를 막지 않는다.
- 의존성(tokio, tokio-util, bytes)은 workspace target 디렉터리에서 공유되어 한 번만 컴파일된다.
- 각 문제의 `[[test]] name = "grade"` 경로는 문제 폴더 밖의 `templates/tests/<id>_<slug>.rs`를 가리킨다. 문제 폴더의 `tests/grade.rs`는 열람용 사본이므로 실수로 수정해도 채점에 영향을 주지 않으며, `reset`이 사본을 복원한다.

### 실행 격리와 timeout

- 컴파일과 테스트 실행 모두 별도 프로세스 그룹에서 실행하고 wall-clock 제한을 둔다(컴파일 300초, 테스트 실행 10초).
- 시간 초과 시 프로세스 그룹 전체에 `SIGKILL`을 보내 무한 루프/데드락이 CLI까지 멈추게 하지 않는다.
- 채점 테스트는 가능한 한 `#[tokio::test(start_paused = true)]`와 Tokio 가상 시간, `Barrier`/`Notify`/oneshot/채널을 사용한다. 실시간 sleep의 미세한 오차나 OS 스케줄링 순서에 의존하지 않는다.
- 실패 가능성이 있는 대기는 테스트 내부에서도 `tokio::time::timeout`으로 감싼다. paused 런타임에서는 데드락 시 가상 시간이 자동 진행되어 Err로 바뀐다.
- 네트워크 문제는 모두 `127.0.0.1:0` 임시 포트와 `tokio::io::duplex`를 사용하며 외부 인터넷에 접속하지 않는다.
- 테스트는 `--test-threads=1`로 실행한다.

### 채점 결과 읽기

- `OUTPUT`에 `CHECK: PASS`, `CHECK: FAIL`, `CHECK: COMPILE ERROR`, `CHECK: TIMEOUT` 중 하나와 함께 테스트 출력/컴파일러 원문이 표시된다.
- `FAIL`은 기대한 테스트 이름 목록(`exercise.toml`의 `tests`)과 실제 통과 결과를 대조해 판정한다. 테스트가 하나라도 빠지거나 panic/크래시/timeout이면 실패다.

### Reference Solution과 `verify`

- 정답은 `solutions/`, 대표 오답은 `wrong_solutions/`에 학습자 파일과 분리되어 있다.
- `cargo run -- verify [번호...]`는 학습자 작업 파일과 진행도를 수정하지 않는다. `.tokio-exercises/staging`의 격리된 staging crate에서 다음을 검증한다.
  1. 메타데이터(힌트 3단계, 문서 링크, 해설 필드, 테스트 이름과 메타 `tests` 일치)
  2. 초기 상태가 의도한 이유로 실패하는가 (timeout이 아닌 테스트 실패 또는 컴파일 오류)
  3. Reference Solution이 두 번 모두 통과하는가 (반복 실행 결정성)
  4. 대표 Wrong Solution이 clean하게 실패하는가 (통과하지 않고 timeout도 아님)
- 각 실행은 작업 파일이 아닌 `templates/`의 원본과 `solutions/`/`wrong_solutions/`를 직접 사용한다.
- 최종 검증 결과: **107/107 문제 통과, 346개 테스트, metadata/initial/reference run1/reference run2/wrong 모두 107/107**.
- `cargo test`는 채점기 자체(진행도 상태 전이, 다음 문제 탐색, 테스트 출력 파서, UI 폭 계산 등)를 검증하며 학습자 문제 테스트와 분리되어 있다.

---

## 7. 커리큘럼 요약

| Chapter | 제목 | 문제 | 핵심 내용 |
|---|---|---|---|
| 00 | Rust Concurrency Foundations | 001~008 (8) | `std::thread`, `JoinHandle`, move closure, scoped thread, `Arc`, `Mutex`, `Send`/`Sync`, SharedCounter |
| 01 | Future Fundamentals | 009~015 (7) | async fn, lazy execution, Future::Output, async block, 소유권, Future 소비, 동기/async 비교 |
| 02 | Await and Concurrency | 016~022 (7) | await, 순차 실행, `tokio::time::sleep` vs `std::thread::sleep`, `join!`, `try_join!`, 순차→동시 리팩터링 |
| 03 | Spawning | 023~030 (8) | `tokio::spawn`, `JoinHandle`, 반환값, detach, panic 처리, `JoinSet`, 병렬 작업 수집기 |
| 04 | Runtime and Scheduling | 031~036 (6) | `#[tokio::main]`, Builder + `block_on`, current_thread/multi_thread, `yield_now`, `spawn_blocking` |
| 05 | Ownership in Async Rust | 037~043 (7) | async 블록 캡처, `async move`, `'static`, `Send`, `Rc`와 await, `Arc` 공유, `LocalSet`/`spawn_local` |
| 06 | Shared State | 044~051 (8) | `Arc<Mutex<T>>`, RAII, await를 가로지르는 guard, 동기 임계 영역 캡슐화, `tokio::sync::Mutex`, `RwLock`, sharding, 동시 KV store/CAS |
| 07 | MPSC Channels | 052~059 (8) | Sender/Receiver, send/recv, 다중 생산자, clone, 종료/Drop, bounded channel, backpressure, producer-consumer pipeline |
| 08 | Message Passing | 060~067 (8) | oneshot, request-response, enum Command, manager task, broadcast, watch, select 채널 병합, actor-style KV store |
| 09 | Select and Cancellation | 068~075 (8) | `select!`, timeout, Future drop 취소, `abort`, cancellation safety 예측, `CancellationToken`, graceful drain |
| 10 | Synchronization and Load Control | 076~081 (6) | `Semaphore`, 동시 실행 제한, `Barrier`, `Notify`, bounded worker pool, 과부하 정책(Rejected/TimedOut/Failed) |
| 11 | Async I/O | 082~088 (7) | AsyncRead/AsyncWrite, TCP listener/client, echo server, 다중 연결, newline framing, length-prefixed protocol |
| 12 | Future Internals | 089~095 (7) | Future 직접 구현, Poll, Context/Waker, custom future, Pin/`!Unpin`, safe block_on executor, wake 기반 task queue/busy polling 비교 |
| 13 | Capstone Project | 096~100 (5) | Mock market data generator, broadcast distribution(Lagged 처리), OMS task, matching engine(price-time priority), 통합 async trading system |
| 14 | Streams, WebSocket & Async Testing | 101~107 (7) | StreamExt filter/fold(VWAP), select! staleness, tokio-tungstenite WebSocket 에코, 실시간 JSON 시세 구독, start_paused 지수 백오프 테스트, Integration Quiz |

챕터별 도입 설명은 `lessons/<chapter_dir>.md`에도 있다. 각 문제의 유형은 Implementation, Compile Fix, Behavioral Experiment, Prediction, Debugging, Mini Project, Integration Quiz, Capstone 중 하나 이상의 학습 목표에 맞게 배치했다.

### Phase 3 우선 학습 경로

처음에는 Chapter 00~02만 풀어도 Tokio 공식 튜토리얼에서 읽은 Shared State/Channels 이전의 개념을 단단히 다질 수 있다. 이후 Chapter 03~08에서 태스크·런타임·소유권·공유 상태·채널을 각각 분리해 연습하고, Chapter 09~12에서 취소·부하 제어·I/O·Future 내부를 거쳐 Chapter 13에서 전체를 통합한다.

### 실시간 시세 / 트레이딩 트랙

Rust 기초(소유권·트레이트·제네릭)와 네트워크 경험이 있고 Tokio는 처음이라면, 모든 문제를 순서대로 반복하지 않고 아래처럼 골라 빠르게 목표에 도달할 수 있다.

1. **빠른 복습(선택)**: Chapter 00은 `std::thread`/`Arc`/`Mutex`/`Send`/`Sync` 기준점이다. 익숙하면 `skip`하거나 훑고 넘어간다.
2. **async 기초**: Chapter 01(Future) → 02(await/join) → 03(spawn/JoinSet) → 04(Runtime) → 05(async 소유권).
3. **시스템 구성**: Chapter 06(공유 상태) → 07(mpsc/backpressure) → 08(oneshot/Command/broadcast) → 09(select!·취소·graceful shutdown) → 10(Semaphore/worker pool).
4. **네트워크**: Chapter 11(TCP/framing) → Chapter 14의 103(staleness) · 104(WebSocket 에코) · 105(WebSocket JSON 시세 구독).
5. **통합**: Chapter 13 Capstone(mock 시세 → broadcast → 전략 → OMS → matching engine) → 107(Integration Quiz). 내부 구현 이해가 필요하면 Chapter 12(Future/Pin/Waker)를 병행한다.

각 챕터의 공식 문서 링크는 `lessons/<chapter_dir>.md`와 `cargo run -- lesson <챕터>`에 있다. Chapter 14는 `futures-util`, `tokio-tungstenite`, `serde`/`serde_json`을 사용하며 모두 workspace 의존성으로 고정돼 있다.

---

## 8. 프로젝트 구조

```text
tokio-exercises/
├── Cargo.toml / Cargo.lock        # workspace + CLI 패키지
├── tokio-exercises.toml           # 프로젝트 루트 마커
├── README.md / CURRICULUM.md / AGENTS.md
├── src/                           # 채점기/CLI 소스
│   ├── main.rs, cli.rs            # 명령 파싱, 명령 구현, 줄 단위 모드
│   ├── tui.rs                     # crossterm TUI, 자동 재채점, 에디터 연동
│   ├── runner.rs                  # cargo 컴파일, 테스트 실행, timeout/kill, staging
│   ├── state.rs, content.rs       # 진행도, 상태 전이, 문제 로딩
│   ├── sync.rs                    # git progress 브랜치 push/pull, 자동 동기화 자식 프로세스
│   ├── ui.rs, model.rs            # 화면 구성, 데이터 모델
│   └── verify.rs                  # verify 명령
├── exercises/
│   └── 00_concurrency_foundations/
│       └── 001_thread_spawn/
│           ├── Cargo.toml         # [[test]] grade -> templates/tests/...
│           ├── exercise.toml      # 목표/이론/요구사항/힌트/해설/문서
│           ├── src/lib.rs         # 학습자가 수정하는 파일
│           └── tests/grade.rs     # 테스트 열람용 사본
├── templates/                     # 최초 상태 원본 + 채점 테스트 원본
│   ├── 001_thread_spawn.rs
│   └── tests/001_thread_spawn.rs
├── solutions/                     # Reference Solutions (107개)
├── wrong_solutions/               # 대표 오답 (107개, verify 전용)
├── lessons/                       # 챕터별 Markdown 레슨
├── tools/                         # 콘텐츠 생성기 (개발자용)
│   ├── build_content.py
│   └── packs/ch00.py ... ch14.py
└── .tokio-exercises/              # (런타임 생성, .gitignore) 진행도/백업/staging
    ├── progress.json              # 진행도 (progress 브랜치에 스냅샷됨)
    └── sync.toml                  # clone별 자동 동기화 설정 (선택)
```

---

## 9. 콘텐츠 유지보수 (개발자용)

문제 콘텐츠의 소스 오브 트루스는 `tools/packs/chNN.py`이며, `exercises/`, `templates/`, `solutions/`, `wrong_solutions/`, `lessons/`, `CURRICULUM.md`는 생성물이다.

```bash
python3 tools/build_content.py      # 생성물 전체 재생성
cargo run -- verify                 # 전체 검증
cargo run -- verify 001 050 100     # 일부 검증
```

주의: 생성기는 `exercises/`를 지우고 다시 쓰므로 **학습자가 풀이를 시작한 뒤에는 실행하지 말 것**. 문제를 수정/추가할 때는 `tools/packs/`를 편집하고 생성 후 `verify`를 통과시켜야 한다. 새 외부 크레이트가 필요한 문제는 pack의 `deps=[...]`에 적고 `Cargo.toml`의 `[workspace.dependencies]` 및 `src/runner.rs::staged_manifest`에도 같은 의존성을 추가한다. 세부 규칙은 `AGENTS.md` 참고.

---

## 10. 알려진 제한과 설계상의 타협

- TUI는 Ratatui 같은 풀 프레임워크 없이 crossterm으로 직접 그린 단순한 스크롤 뷰다. 마우스, 검색, 문법 강조는 지원하지 않는다.
- TUI의 자동 재채점은 현재 문제 화면(`Exercise` view)에서만 감시한다. 에디터 종료 후에는 항상 즉시 재채점한다. 파일 저장과 컴파일이 겹치면 다음 폴링에서 한 번 더 채점될 수 있다.
- `run`은 별도 binary가 아니라 문제의 테스트 하네스를 `--nocapture`로 실행한다. 테스트가 `#[tokio::test]`이므로 출력은 테스트 실행 결과를 포함한다.
- 일부 문제(예: `std::thread::spawn` 사용 여부, `thread::scope` 사용 여부)는 입출력만으로 구현 방식을 완전히 강제할 수 없다. 해당 문제는 `CODE REVIEW (자동 채점 외)` 항목으로 분리했고, `verify`가 이를 자동 검증했다고 주장하지 않는다.
- 채점 테스트는 학습자가 열람할 수 있다. 이 프로젝트는 자격 시험이 아니라 개인 학습 도구이므로 anti-cheat를 목표로 하지 않는다. 테스트 사본(`tests/grade.rs`)을 수정해도 채점에는 원본 `templates/tests/`가 사용된다.
- Windows는 지원하지 않는다(process group kill에 `libc` 사용). macOS에서 개발/검증했고 Linux에서도 동일하게 동작하도록 Unix API만 사용한다.
- `verify`의 Reference Solution 2회 실행은 결정성 확인 비용을 위해 같은 테스트를 두 번 실행한다. 전체 검증은 장비에 따라 약 5분 걸린다(개발 환경 실측 5분 15초).
- 진행도 파일 손상 시 복구는 `check-all`로 가능하지만, 시도 횟수·힌트 사용 기록·현재 문제는 복원되지 않는다.
- `progress` 브랜치에는 진행도와 학습자 소스가 그대로 들어간다. 공개 저장소이므로 개인 풀이를 공유하고 싶지 않다면 `main`만 clone/fork하거나 `[sync]` 설정을 끄고 사용하면 된다. 자동 동기화는 기본 비활성이며 `sync --enable-auto`로 clone별로 켠다.
- `progress` 브랜치 push 실패 시(오프라인, 권한 없음, 잠금 경합) 자동 동기화는 조용히 건너뛴다. 수동 `cargo run -- sync`는 오류와 해결 방법을 출력한다.
- Rust 1.85+를 요구한다(테스트에서 `std::task::Waker::noop()` 등 사용).
- Chapter 14의 WebSocket 테스트는 `127.0.0.1:0` 로컬 mock 서버와 5초 wall-clock timeout을 사용한다. 실제 거래소 API에는 연결하지 않는다.
- `watch`는 통과 시 다음 문제로 자동 이동한다(학습자 요청에 따른 동작이며, Rustlings처럼 다음 문제에서 Enter를 기다리지 않는다). 이전 문제 화면은 지워지고 `✓ Exercise NNN 통과` 배너만 남는다.
- 프로젝트/바이너리 이름은 기존 `tokio-exercises`를 유지한다. 별도 `tokiolings` 패키지명 변경은 기존 설정·경로 호환성 때문에 하지 않았다.
