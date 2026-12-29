# tokiolings — Tokio 비동기 Rust 실습

Tokio와 async Rust를 **직접 코드를 고치고, 저장하고, 채점 결과를 보면서** 배우는 로컬 실습 프로젝트다. Rustlings와 같은 방식으로 동작하며, 총 **107문제 / 15개 챕터 / 346개 자동 채점 테스트**로 구성되어 있다.

- 저장소: <https://github.com/DarrenKwonDev/tokiolings>
- 전체 목차: [`CURRICULUM.md`](CURRICULUM.md)
- 챕터별 개념·공식 문서: `cargo run -- lesson <챕터>` 또는 `lessons/`
- 개발자/에이전트용 문서: [`AGENTS.md`](AGENTS.md)

---

## 1. 시작하기

필요한 것: Rust stable(1.85+), Cargo, macOS 또는 Linux 터미널. 최초 의존성 다운로드 외에는 인터넷이 필요 없다. (Chapter 14의 WebSocket 테스트도 로컬 mock 서버만 사용한다.)

```bash
git clone https://github.com/DarrenKwonDev/tokiolings.git
cd tokiolings
cargo build
cargo run -- watch
```

`watch`가 기본 학습 모드다. 이 명령 하나를 터미널 한쪽에 띄워 두고, 다른 창(또는 같은 터미널의 에디터)에서 문제 파일만 편집하면 된다.

```text
──────────────────────────────────────────────────────────────────────────────
 001 · std::thread::spawn                                      0/107 [░░░░░░░░]
──────────────────────────────────────────────────────────────────────────────
 파일   exercises/00_concurrency_foundations/001_thread_spawn/src/lib.rs
 결과   ✗ FAIL (3 tests failed, 386ms)

 출력   running 3 tests
        test repeatable ... FAILED
        ...
```

- **파일** 경로는 클릭 가능한 링크(OSC 8)다. 터미널에서 Cmd/Ctrl+클릭하면 에디터에서 열린다.
- 문제 파일 상단 주석에 학습 목표·요구사항·제약이 있고, 본문의 `todo!()` 또는 의도적 컴파일 오류를 고치면 된다.
- 파일을 저장할 때마다 자동으로 컴파일 + 테스트가 돌아간다.
- 통과하면 화면이 지워지고 `✓ Exercise 001 통과` 배너와 **다음 미해결 문제**가 나온다. 다음 파일을 열어 계속 진행하면 된다.
- 출력이 길면 터미널을 스크롤하거나 `cargo run -- check <번호>`로 다시 확인하면 된다. 전체 해설은 통과 후 `cargo run -- check <번호>`에서 볼 수 있다.
- 힌트는 watch를 띄운 터미널이 아니라 **다른 터미널**에서 `cargo run -- hint`로 확인한다.

### 에디터와 함께 쓰기

```bash
# 터미널 A
cargo run -- watch

# 터미널 B (helix 예시)
hx exercises/00_concurrency_foundations/001_thread_spawn/src/lib.rs
```

`watch` 화면에 표시된 경로를 그대로 열어 저장만 하면 된다. 처음부터 다시 배우고 싶은 문제를 지정하려면 `cargo run -- watch 045`처럼 번호를 줄 수 있다.

> `cargo install --path . --locked` 후에는 `tokio-exercises watch`처럼 짧게 실행할 수도 있다.

---

## 2. 하루 학습 흐름

1. `cargo run -- watch` 실행 (다른 터미널에서 에디터로 현재 문제 파일 열기)
2. 문제 파일 상단의 목표·요구사항을 읽고 코드 작성
3. 저장 → 자동 채점 → `OUTPUT`의 컴파일러/테스트 메시지 확인
4. 30분 이상 막히면 다른 터미널에서 힌트 한 단계씩 확인
   ```bash
   cargo run -- hint          # 현재 문제의 다음 힌트
   cargo run -- hint 012 2    # 012번 문제의 Hint 2까지
   ```
5. 통과하면 `✓ Exercise NNN 통과`가 뜨고 다음 문제로 자동 이동
6. 필요하면 `cargo run -- check <번호>`로 AFTER SOLUTION 해설 복습
7. 그날 끝내고 다른 컴퓨터에서 이어서 하려면 진행도 동기화(6절)만 확인

정답이 도저히 떠오르지 않으면 `cargo run -- solution <번호>`로 정답을 볼 수 있다. 대신 어느 줄에서 막혔는지 먼저 정리해 보고, 본 문제는 `list`에서 `*`(정답 열람)로 표시된다.

---

## 3. 어디서부터 풀까?

### 처음부터 순서대로

Chapter 00 → 13 → 14 순서가 선수 지식 순서다. 특히 최소한 Chapter 00~02는 훑고 가는 것을 권한다.

| Chapter | 제목 | 내용 |
|---|---|---|
| 00~02 | 기초 | thread/Arc/Mutex/Send-Sync → Future → await/join |
| 03~05 | 실행과 소유권 | spawn/JoinSet → Runtime → async 소유권/Send/'static |
| 06~08 | 공유 상태와 메시지 | Mutex/RwLock → mpsc/backpressure → oneshot/broadcast/watch |
| 09~10 | 취소와 부하 제어 | select!/timeout/CancellationToken/graceful shutdown → Semaphore/worker pool |
| 11~12 | 네트워크와 내부 | TCP/프레이밍 → Future/Pin/Waker/executor 직접 구현 |
| 13 | Capstone | mock 시세 → broadcast → 전략 → OMS → matching engine → 통합 트레이딩 시스템 |
| 14 | Streams, WebSocket & Async Testing | StreamExt/VWAP, staleness 감지, WebSocket 시세 구독, start_paused 테스트, Integration Quiz |

### 실시간 시세 / 트레이딩 목표라면

Rust 기초(소유권·트레이트·제네릭)와 네트워크 경험이 있고 Tokio가 처음이라면 이렇게 골라도 된다.

1. Chapter 00 (익숙하면 `skip`, 또는 빠르게 훑기)
2. Chapter 01(Future) → 02(await/join) → 03(spawn) → 04(Runtime) → 05(async 소유권)
3. Chapter 06(공유 상태) → 07(mpsc/backpressure) → 08(oneshot/Command/broadcast) → 09(select!/취소/graceful shutdown) → 10(Semaphore/worker pool)
4. Chapter 11(TCP/framing) → 103(staleness) → 104(WebSocket 에코) → 105(WebSocket JSON 시세 구독)
5. Chapter 13 Capstone → 107(Integration Quiz). 내부가 궁금하면 Chapter 12(Future/Pin/Waker)를 병행

Chapter 14는 `futures-util`, `tokio-tungstenite`, `serde`/`serde_json`을 사용한다. 최초 빌드 때 의존성을 내려받느라 다른 챕터보다 조금 더 걸릴 수 있다.

---

## 4. 명령어 (학습용)

번호는 `1`, `001` 모두 되고, 생략하면 현재 문제를 사용한다.

| 명령 | 하는 일 |
|---|---|
| `cargo run -- watch [번호]` | 파일 저장마다 자동 채점, 통과 시 다음 문제로 자동 이동 (기본 학습 모드) |
| `cargo run` | 대화형 TUI(또는 비TTY 줄 단위 모드) |
| `cargo run -- list` | 전체 문제 목록·상태·챕터별 진행률 (정답 열람 문제는 제목 뒤 `*`) |
| `cargo run -- status` | 전체/챕터별 진행도, 시도 횟수, 정답 열람 개수 |
| `cargo run -- hint [번호] [단계]` | 힌트 공개. `hint`(다음 단계), `hint 12 2`, `hint current 2` |
| `cargo run -- check [번호]` | 지금 바로 채점 + 전체 출력 + 통과 시 해설 |
| `cargo run -- run [번호]` | 채점 기록 없이 테스트 출력만 실행 (`--nocapture`) |
| `cargo run -- next` / `prev` | 다음 / 이전 미해결 문제로 이동 |
| `cargo run -- goto <번호>` | 특정 문제로 이동 (통과한 문제 재복습용) |
| `cargo run -- skip <번호>` / `unskip <번호>` | 건너뜀 표시 / 해제 |
| `cargo run -- solution <번호>` | 명시적으로 Reference Solution 보기 |
| `cargo run -- edit [번호]` | `$VISUAL`/`$EDITOR`(없으면 `vi`)로 문제 파일 열기 |
| `cargo run -- reset <번호>` | 최초 템플릿으로 복원 (현재 코드는 `.tokio-exercises/backups/`에 백업) |
| `cargo run -- lesson <챕터\|번호>` | 챕터 레슨 Markdown 출력 (예: `lesson 14`) |

### 대화형 TUI 키 (`cargo run`)

`j/k`·`PgUp/PgDn`·`g/G` 스크롤, `c` 채점, `r` 실행만, `h` 힌트, `e` 에디터로 편집(종료 후 자동 재채점), `n/p` 다음/이전, `s` 건너뜀, `l` 목록, `i` 통과 해설, `q` 종료. 에디터를 별도 창에서 열어 저장해도 현재 문제 화면이면 자동 재채점된다.

---

## 5. 진행도·상태·백업

- 진행도는 `.tokio-exercises/progress.json`에 저장된다. 현재 문제, 문제별 상태(`시작 전 / 진행 중 / 통과 / 재검토 필요 / 건너뜀`), 시도 횟수, 힌트 사용 단계, 정답 열람 여부(`solution_viewed`), 최초 완료 시각이 기록된다.
- 통과한 뒤 소스를 다시 수정하면 다음 실행에서 `Needs Review`가 된다. 다시 통과하면 `Passed`로 돌아온다.
- `reset <번호>`는 현재 코드를 `.tokio-exercises/backups/<번호>_<시각>.rs`에 백업한 뒤 템플릿으로 되돌리고 해당 문제 기록을 초기화한다. `reset --all`은 전체 복원이다.
- 진행도 파일이 깨지면 `.tokio-exercises/progress.corrupt-<시각>.json`으로 옮겨지고 새로 시작한다.

---

## 6. 다른 컴퓨터에서 이어하기 (GitHub 동기화)

저장소에는 두 가지 쓰임의 브랜치가 있다.

- **`main`**: 모두가 내려받는 공용 버전. 모든 문제가 미해결 템플릿 상태다. 다른 사람은 clone 후 바로 시작하면 된다.
- **`progress`**: 내 진행도(`progress.json`)와 내가 수정한 문제 소스(`exercises/*/*/src/lib.rs`)의 스냅샷. `main`은 건드리지 않는다.

```bash
# 다른 컴퓨터에서 이어서 할 때 (1회)
git clone https://github.com/DarrenKwonDev/tokiolings.git
cd tokiolings
cargo build
cargo run -- sync --pull          # 원격 progress에서 진행도 + 수정한 소스 복원 (로컬 파일은 backups/pull_*에 백업)
cargo run -- sync --enable-auto   # 이 clone에서 자동 저장/복원 켜기 (로컬 전용, git에 커밋 안 됨)

# 이후에는 watch만 실행하면 된다.
cargo run -- watch
```

- **자동 저장**: `sync --enable-auto`를 켜면 채점·힌트·스킵·정답 열람·리셋 등으로 진행도가 저장될 때마다 백그라운드에서 `origin/progress`로 커밋 + push한다.
- **자동 복원**: `watch`/대화형 모드 시작 시 원격 `progress`가 로컬보다 최신이면 먼저 복원한다.
- **수동 동기화**:
  ```bash
  cargo run -- sync          # 최신 쪽 기준 (원격이 최신이면 pull, 로컬이 최신이면 push)
  cargo run -- sync --pull   # 원격 강제 복원
  cargo run -- sync --push   # 로컬 강제 저장
  cargo run -- sync --enable-auto
  ```
- 자동 동기화는 clone마다 opt-in이다. 다른 사람이 이 저장소를 clone해도 작성자의 진행도를 자동으로 가져오지 않는다.
- 다른 사람이 **자기 진행도**를 GitHub에 저장하려면 저장소를 fork하고 `git remote set-url origin <자기 fork URL>` 후 `sync --enable-auto`를 켜면 된다.
- 오프라인이거나 push 권한이 없으면 자동 동기화는 조용히 건너뛴다. 로컬 진행도는 그대로 남고 다음 기회에 다시 시도한다. 수동 `sync`는 오류 원인을 출력한다.
- `progress` 브랜치에는 내 풀이 코드가 그대로 들어간다(공개 저장소). 개인 풀이를 공개하고 싶지 않으면 fork하거나 비공개 저장소로 옮겨 쓰면 된다.

---

## 7. 막혔을 때

- **먼저 읽을 것**: `OUTPUT`에 나오는 실제 컴파일러/테스트 에러. 에러를 요약하지 않는다.
- **힌트**: 개념 → API/방향 → 코드 구조 순 3단계다. 한 단계씩만 본다.
- **정답을 봐야 할 때**: `cargo run -- solution <번호>`. 본 뒤에는 꼭 `reset <번호>`로 지우고 다시 풀어보는 것을 권한다.
- **화면이 안 바뀔 때**: 다른 터미널에서 `cargo run -- check <번호>`로 현재 상태를 확인한다. 파일을 저장했는지, 올바른 문제 파일을 열었는지 확인한다.
- **오프라인**: 한 번 `cargo build`를 해 두면 인터넷 없이 학습할 수 있다. 동기화만 조용히 건너뛴다.
- **처음 상태로 돌아가기**: `cargo run -- reset --all` (모든 코드 백업 후 진행도 초기화).

문제별 목표·이론·API 목록·힌트·해설은 각 `exercise.toml`과 TUI/`check`에서 볼 수 있고, 챕터 도입 설명은 `cargo run -- lesson <챕터>`로 볼 수 있다.
