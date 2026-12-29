# Tokio Exercises - Curriculum

총 107문제. 각 챕터는 앞 챕터의 개념을 전제로 하며, Chapters 13-14는 실시간 시세/트레이딩 시스템으로 앞의 내용을 조합한다.
문제별 목표/요구사항/힌트/해설은 `exercises/`와 CLI(`cargo run`)에서 확인한다.

| Chapter | 제목 | 문제 | 범위 | 난이도 흐름 |
|---|---|---|---|---|
| 00 | Rust Concurrency Foundations | 001~008 / 8문제 | OS Thread, 소유권 이전, Arc/Mutex, Send/Sync로 Tokio 이전의 기준점 만들기 | Beginner → Intermediate |
| 01 | Future Fundamentals | 009~015 / 7문제 | async fn, lazy execution, Future::Output, async block, 소유권과 소비 | Beginner |
| 02 | Await and Concurrency | 016~022 / 7문제 | await, 순차 실행과 동시 실행, 비동기 sleep, join!/try_join! | Beginner → Intermediate |
| 03 | Spawning | 023~030 / 8문제 | tokio::spawn, JoinHandle, 태스크 독립 실행, panic 처리, JoinSet | Beginner → Intermediate |
| 04 | Runtime and Scheduling | 031~036 / 6문제 | #[tokio::main], Runtime Builder, current_thread/multi_thread, yield_now, spawn_blocking | Beginner → Intermediate |
| 05 | Ownership in Async Rust | 037~043 / 7문제 | async 블록 캡처, async move, 'static/Send, Rc와 LocalSet | Intermediate → Advanced |
| 06 | Shared State | 044~051 / 8문제 | Arc<Mutex<T>>, 임계 영역과 await, tokio::sync::Mutex, RwLock, sharding, KV store | Intermediate → Advanced |
| 07 | MPSC Channels | 052~059 / 8문제 | mpsc Sender/Receiver, send/recv, clone, 종료, bounded channel, backpressure, pipeline | Beginner → Advanced |
| 08 | Message Passing | 060~067 / 8문제 | oneshot, request-response, enum Command, manager/actor, broadcast, watch, select, actor KV store | Beginner → Advanced |
| 09 | Select and Cancellation | 068~075 / 8문제 | select!, timeout, Future 취소, abort, cancellation safety, CancellationToken, graceful shutdown | Intermediate → Advanced |
| 10 | Synchronization and Load Control | 076~081 / 6문제 | Semaphore, 동시 실행 제한, Barrier, Notify, bounded worker pool, 과부하 오류 정책 | Intermediate → Advanced |
| 11 | Async I/O | 082~088 / 7문제 | AsyncRead/AsyncWrite, TcpListener/TcpStream, echo server, 다중 연결, 프레이밍, length-prefixed 프로토콜 | Intermediate → Advanced |
| 12 | Future Internals | 089~095 / 7문제 | Future 직접 구현, Poll, Context/Waker, Pin/!Unpin, 간단한 executor, wake 기반 task queue | Intermediate → Challenge |
| 13 | Capstone Project | 096~100 / 5문제 | Mock Market Data → Distribution → Strategy → OMS → Matching Engine → Execution Report → Backpressure → Graceful Shutdown | Intermediate → Capstone |
| 14 | Streams, WebSocket & Async Testing | 101~107 / 7문제 | StreamExt 필터·VWAP 집계, timeout 기반 staleness, WebSocket 에코, 실시간 시세 구독, start_paused 결정적 테스트 | Beginner → Advanced |

## 전체 문제 목록

### Chapter 00. Rust Concurrency Foundations

- **001 std::thread::spawn** — Implementation, Beginner, ~4분
- **002 JoinHandle과 반환값** — Implementation, Beginner, ~5분
- **003 move closure와 소유권 이전** — Compile Fix, Beginner, ~6분
- **004 Scoped Threads** — Implementation, Beginner, ~6분
- **005 Arc와 공유 소유권** — Implementation, Beginner, ~6분
- **006 Mutex와 MutexGuard** — Implementation, Beginner, ~7분
- **007 Send와 Sync** — Prediction, Beginner, ~6분
- **008 Shared Counter 종합 실습** — Mini Project, Intermediate, ~12분

### Chapter 01. Future Fundamentals

- **009 async fn 호출과 반환값** — Implementation, Beginner, ~3분
- **010 Lazy Execution** — Behavioral Experiment, Beginner, ~5분
- **011 Future의 Output** — Implementation, Beginner, ~4분
- **012 async block** — Implementation, Beginner, ~4분
- **013 Future와 소유권** — Implementation, Intermediate, ~6분
- **014 Future의 중복 사용 및 소비** — Compile Fix, Intermediate, ~7분
- **015 일반 함수와 async 함수 비교** — Behavioral Experiment, Beginner, ~5분

### Chapter 02. Await and Concurrency

- **016 await 기본 사용** — Implementation, Beginner, ~3분
- **017 Sequential Execution** — Behavioral Experiment, Beginner, ~6분
- **018 비동기 sleep** — Implementation, Beginner, ~5분
- **019 std::thread::sleep과 tokio::time::sleep 비교** — Behavioral Experiment, Intermediate, ~7분
- **020 tokio::join!** — Implementation, Beginner, ~5분
- **021 tokio::try_join!** — Implementation, Intermediate, ~7분
- **022 순차 실행을 동시 실행으로 변경** — Debugging, Intermediate, ~8분

### Chapter 03. Spawning

- **023 tokio::spawn** — Implementation, Beginner, ~4분
- **024 JoinHandle** — Implementation, Beginner, ~5분
- **025 태스크 반환값** — Implementation, Beginner, ~5분
- **026 JoinHandle drop과 detach** — Behavioral Experiment, Intermediate, ~7분
- **027 여러 태스크 생성 및 결과 수집** — Implementation, Intermediate, ~8분
- **028 태스크 내부 panic 처리** — Implementation, Intermediate, ~7분
- **029 JoinSet** — Implementation, Intermediate, ~8분
- **030 병렬 작업 수집기 구현** — Mini Project, Intermediate, ~12분

### Chapter 04. Runtime and Scheduling

- **031 #[tokio::main] 이해** — Implementation, Beginner, ~5분
- **032 Runtime 직접 생성 및 block_on** — Implementation, Intermediate, ~7분
- **033 current_thread runtime** — Behavioral Experiment, Intermediate, ~7분
- **034 multi_thread runtime** — Behavioral Experiment, Intermediate, ~8분
- **035 yield_now와 협력적 스케줄링** — Behavioral Experiment, Intermediate, ~7분
- **036 spawn_blocking** — Implementation, Intermediate, ~8분

### Chapter 05. Ownership in Async Rust

- **037 async block의 캡처** — Implementation, Intermediate, ~6분
- **038 async move** — Implementation, Intermediate, ~6분
- **039 'static bound** — Compile Fix, Intermediate, ~7분
- **040 Send bound** — Compile Fix, Intermediate, ~8분
- **041 Rc와 await** — Debugging, Intermediate, ~7분
- **042 Arc를 이용한 공유** — Implementation, Intermediate, ~8분
- **043 LocalSet과 spawn_local** — Implementation, Advanced, ~10분

### Chapter 06. Shared State

- **044 Arc<Mutex<T>>** — Implementation, Intermediate, ~7분
- **045 MutexGuard와 RAII** — Implementation, Beginner, ~5분
- **046 await를 가로지르는 MutexGuard** — Behavioral Experiment, Intermediate, ~8분
- **047 동기 함수로 임계 영역 캡슐화** — Debugging, Intermediate, ~7분
- **048 tokio::sync::Mutex** — Implementation, Intermediate, ~7분
- **049 RwLock** — Implementation, Intermediate, ~9분
- **050 Lock Contention과 Sharding** — Implementation, Advanced, ~12분
- **051 Concurrent Key-Value Store** — Mini Project, Advanced, ~15분

### Chapter 07. MPSC Channels

- **052 Sender와 Receiver** — Implementation, Beginner, ~4분
- **053 send와 recv** — Implementation, Beginner, ~6분
- **054 Multiple Producers** — Implementation, Intermediate, ~7분
- **055 Sender clone** — Implementation, Intermediate, ~7분
- **056 채널 종료와 Drop** — Implementation, Intermediate, ~7분
- **057 Bounded Channel** — Behavioral Experiment, Intermediate, ~7분
- **058 Backpressure** — Behavioral Experiment, Intermediate, ~8분
- **059 Producer-Consumer 시스템** — Mini Project, Advanced, ~15분

### Chapter 08. Message Passing

- **060 oneshot** — Implementation, Beginner, ~5분
- **061 Request-Response** — Implementation, Intermediate, ~9분
- **062 enum 기반 Command** — Implementation, Intermediate, ~10분
- **063 Manager Task** — Implementation, Intermediate, ~10분
- **064 broadcast** — Implementation, Intermediate, ~8분
- **065 watch** — Implementation, Intermediate, ~8분
- **066 Channel Selection** — Implementation, Intermediate, ~10분
- **067 Actor-style Key-Value Store** — Mini Project, Advanced, ~18분

### Chapter 09. Select and Cancellation

- **068 tokio::select!** — Implementation, Intermediate, ~6분
- **069 여러 채널 동시 대기** — Implementation, Intermediate, ~8분
- **070 Timeout** — Implementation, Intermediate, ~6분
- **071 Future Cancellation** — Behavioral Experiment, Intermediate, ~7분
- **072 JoinHandle::abort** — Behavioral Experiment, Intermediate, ~7분
- **073 Cancellation Safety** — Prediction, Advanced, ~8분
- **074 CancellationToken** — Implementation, Intermediate, ~9분
- **075 Graceful Shutdown** — Mini Project, Advanced, ~15분

### Chapter 10. Synchronization and Load Control

- **076 Semaphore** — Implementation, Intermediate, ~5분
- **077 동시 실행 개수 제한** — Implementation, Intermediate, ~10분
- **078 Barrier** — Behavioral Experiment, Intermediate, ~8분
- **079 Notify** — Behavioral Experiment, Intermediate, ~6분
- **080 Bounded Worker Pool** — Mini Project, Advanced, ~15분
- **081 과부하 처리 및 오류 정책** — Mini Project, Advanced, ~18분

### Chapter 11. Async I/O

- **082 AsyncRead / AsyncWrite** — Implementation, Intermediate, ~8분
- **083 TCP Listener** — Implementation, Intermediate, ~6분
- **084 TCP Client** — Implementation, Intermediate, ~7분
- **085 Echo Server** — Implementation, Intermediate, ~10분
- **086 Multiple Connections** — Implementation, Advanced, ~12분
- **087 Framing과 Partial Read** — Implementation, Advanced, ~12분
- **088 Length-prefixed Protocol** — Mini Project, Advanced, ~16분

### Chapter 12. Future Internals

- **089 Future trait 직접 구현** — Implementation, Intermediate, ~8분
- **090 Poll::Ready / Poll::Pending** — Behavioral Experiment, Intermediate, ~8분
- **091 Context와 Waker** — Implementation, Advanced, ~15분
- **092 Custom Future** — Implementation, Advanced, ~10분
- **093 Pin과 Unpin 기초** — Implementation, Advanced, ~12분
- **094 간단한 Executor** — Mini Project, Advanced, ~18분
- **095 Task Queue 및 Wake-up 실험** — Mini Project, Challenge, ~25분

### Chapter 13. Capstone Project

- **096 Mock Market Data Generator** — Implementation, Intermediate, ~12분
- **097 Market Data Distribution** — Mini Project, Advanced, ~18분
- **098 Order Management Task** — Mini Project, Advanced, ~15분
- **099 Simplified Matching Engine** — Mini Project, Challenge, ~25분
- **100 Integrated Async Trading System** — Capstone, Capstone, ~60분

### Chapter 14. Streams, WebSocket & Async Testing

- **101 StreamExt로 큰 체결만 필터링** — Implementation, Beginner, ~6분
- **102 Stream fold로 VWAP 계산** — Implementation, Beginner, ~8분
- **103 select!로 시세 지연(stale) 감지** — Implementation, Intermediate, ~9분
- **104 WebSocket 에코 클라이언트** — Implementation, Intermediate, ~10분
- **105 실시간 시세 WebSocket 구독** — Implementation, Advanced, ~15분
- **106 지수 백오프 주문 재시도와 가상 시간 테스트** — Implementation, Intermediate, ~10분
- **107 Integration Quiz: 시세 수집 루프** — Integration Quiz, Advanced, ~12분
