# Chapter 06. Shared State

Tokio에서 공유 상태를 다루는 방법은 크게 두 가지다. 상태를 소유한 태스크에게 메시지로 요청하거나(Chapter 08), `Arc`로 감싼 동기화 프리미티브를 직접 공유하는 것이다. 이 챕터는 후자를 다룬다.

핵심 질문은 "락을 언제 잡고 언제 놓는가"다. `std::sync::Mutex`는 짧은 동기 임계 영역에 빠르지만, guard를 await 너머로 들고 가면 Future가 Send가 아니게 된다. `tokio::sync::Mutex`는 guard를 await 너머로 들고 갈 수 있지만 그만큼 비용이 있고, 잘못 쓰면 병렬성을 불필요하게 막는다. `RwLock`은 읽기 다중/쓰기 단독을 허용하고, 경합이 심하면 키를 여러 shard로 나누는 기법을 고려한다.

## 학습 목표

- Arc<Mutex<T>>를 여러 Tokio 태스크에서 공유해 안전하게 갱신한다.
- MutexGuard가 drop될 때 잠금이 해제되는 RAII를 이해한다.
- std::sync::Mutex guard를 await 너머로 들고 가지 않도록 임계 영역을 캡슐화한다.
- tokio::sync::Mutex로 guard를 await 너머로 유지하는 패턴과 그 비용을 이해한다.
- RwLock의 동시 읽기와 sharding으로 경합을 줄이는 아이디어를 이해한다.
- RwLock 기반 Concurrent Key-Value Store와 compare-and-swap을 구현한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 044 | Arc<Mutex<T>> | Intermediate | Implementation | 7분 |
| 045 | MutexGuard와 RAII | Beginner | Implementation | 5분 |
| 046 | await를 가로지르는 MutexGuard | Intermediate | Behavioral Experiment | 8분 |
| 047 | 동기 함수로 임계 영역 캡슐화 | Intermediate | Debugging | 7분 |
| 048 | tokio::sync::Mutex | Intermediate | Implementation | 7분 |
| 049 | RwLock | Intermediate | Implementation | 9분 |
| 050 | Lock Contention과 Sharding | Advanced | Implementation | 12분 |
| 051 | Concurrent Key-Value Store | Advanced | Mini Project | 15분 |

## 참고

Tokio 공식 문서는 임계 영역 안에 await가 없다면 std::sync::Mutex를 권장한다. tokio::sync::Mutex는 정말로 await를 가로질러 guard를 유지해야 할 때만 사용한다.

## 공식 문서

- [Tokio Tutorial - Shared State](https://tokio.rs/tokio/tutorial/shared-state)
- [tokio::sync::Mutex](https://docs.rs/tokio/latest/tokio/sync/struct.Mutex.html)
- [tokio::sync::RwLock](https://docs.rs/tokio/latest/tokio/sync/struct.RwLock.html)
- [std::sync::Mutex](https://doc.rust-lang.org/std/sync/struct.Mutex.html)
