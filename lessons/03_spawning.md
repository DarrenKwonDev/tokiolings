# Chapter 03. Spawning

`tokio::spawn`은 Future를 **태스크(Task)** 로 만들어 Tokio 런타임의 스케줄러에 맡긴다. 태스크는 OS 스레드와 1:1이 아니다. 여러 태스크가 소수의 워커 스레드 위에서 번갈아 실행된다. 태스크는 독립적으로 실행되므로 호출자가 JoinHandle을 기다리지 않아도 계속 진행할 수 있고, JoinHandle을 drop해도 태스크는 취소되지 않는다.

이 챕터에서는 태스크 생성, JoinHandle로 결과/panic 수집, detach 의미, 여러 태스크를 JoinSet으로 관리하는 방법을 다룬다. 모든 테스트는 가상 시간을 사용해 태스크들이 실제로 겹쳐 실행되는지 확인한다.

## 학습 목표

- tokio::spawn으로 독립적인 태스크를 만들고 JoinHandle로 결과를 받는다.
- JoinHandle을 drop하는 것과 abort하는 것의 차이를 설명한다.
- 태스크 안에서 발생한 panic이 JoinError로 호출자에게 전달되는 것을 확인한다.
- JoinSet으로 동적으로 늘어나는 태스크를 수집하고 정리한다.
- 여러 태스크의 완료 순서가 비결정적일 수 있음을 인정하고 정렬 등으로 결과를 안정화한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 023 | tokio::spawn | Beginner | Implementation | 4분 |
| 024 | JoinHandle | Beginner | Implementation | 5분 |
| 025 | 태스크 반환값 | Beginner | Implementation | 5분 |
| 026 | JoinHandle drop과 detach | Intermediate | Behavioral Experiment | 7분 |
| 027 | 여러 태스크 생성 및 결과 수집 | Intermediate | Implementation | 8분 |
| 028 | 태스크 내부 panic 처리 | Intermediate | Implementation | 7분 |
| 029 | JoinSet | Intermediate | Implementation | 8분 |
| 030 | 병렬 작업 수집기 구현 | Intermediate | Mini Project | 12분 |

## 참고

tokio::spawn에 넘기는 Future는 Send + 'static이어야 한다. 태스크가 호출자와 독립적으로 스케줄되기 때문이다. JoinHandle::await의 결과는 Result<T, JoinError>다.

## 공식 문서

- [tokio::spawn](https://docs.rs/tokio/latest/tokio/task/fn.spawn.html)
- [tokio::task::JoinHandle](https://docs.rs/tokio/latest/tokio/task/struct.JoinHandle.html)
- [tokio::task::JoinSet](https://docs.rs/tokio/latest/tokio/task/struct.JoinSet.html)
- [Tokio Tutorial - Spawning](https://tokio.rs/tokio/tutorial/spawning)
