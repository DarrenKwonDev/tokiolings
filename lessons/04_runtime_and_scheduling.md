# Chapter 04. Runtime and Scheduling

Tokio 런타임(Runtime)은 Future를 poll하고, 깨어난 태스크를 스케줄링하며, 타이머와 I/O 드라이버를 구동하는 실행 환경이다. `#[tokio::main]`은 이 런타임을 만들어 `main`을 `block_on`으로 감싸 주는 매크로일 뿐이다. 직접 `Builder`로 런타임을 만들 줄 알면 라이브러리 코드나 테스트에서 런타임을 더 유연하게 다룰 수 있다.

`current_thread` 런타임은 한 OS 스레드 위에서 모든 태스크를 협력적으로 실행하고, `multi_thread` 런타임은 워커 스레드 풀을 사용한다. 어느 쪽이든 태스크는 `.await` 지점에서 양보해야 다른 태스크가 실행된다. CPU를 오래 쓰는 작업은 `spawn_blocking`이나 별도 스레드로 격리해야 한다. Rayon은 CPU-bound 병렬 작업을 데이터 병렬 방식으로 처리하는 별도 라이브러리로, Tokio의 비동기 I/O와는 역할이 다르다.

## 학습 목표

- #[tokio::main]이 런타임을 만들고 block_on을 호출하는 매크로임을 설명한다.
- Builder로 current_thread / multi_thread 런타임을 직접 만들고 block_on한다.
- current_thread에서는 태스크가 호출한 OS 스레드와 같은 스레드에서 실행됨을 확인한다.
- multi_thread 런타임의 워커 수와 태스크 실행 스레드를 관찰한다.
- yield_now가 협력적 스케줄링에서 다른 태스크에 실행 기회를 주는 역할을 이해한다.
- spawn_blocking으로 블로킹 작업을 전용 스레드로 격리한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 031 | #[tokio::main] 이해 | Beginner | Implementation | 5분 |
| 032 | Runtime 직접 생성 및 block_on | Intermediate | Implementation | 7분 |
| 033 | current_thread runtime | Intermediate | Behavioral Experiment | 7분 |
| 034 | multi_thread runtime | Intermediate | Behavioral Experiment | 8분 |
| 035 | yield_now와 협력적 스케줄링 | Intermediate | Behavioral Experiment | 7분 |
| 036 | spawn_blocking | Intermediate | Implementation | 8분 |

## 참고

CPU-bound 작업은 Tokio 워커를 오래 점유하면 안 된다. 짧으면 spawn_blocking, 데이터 병렬 대량 연산이면 Rayon 같은 라이브러리를 고려한다. 둘 다 'await 지점'이 없는 계산을 다루는 도구라는 점이 비동기 I/O와 다르다.

## 공식 문서

- [tokio::main](https://docs.rs/tokio/latest/tokio/attr.main.html)
- [tokio::runtime::Builder](https://docs.rs/tokio/latest/tokio/runtime/struct.Builder.html)
- [tokio::task::yield_now](https://docs.rs/tokio/latest/tokio/task/fn.yield_now.html)
- [tokio::task::spawn_blocking](https://docs.rs/tokio/latest/tokio/task/fn.spawn_blocking.html)
