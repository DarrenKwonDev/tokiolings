# Chapter 02. Await and Concurrency

`.await`는 "호출"이 아니라 "완료될 때까지 현재 작업을 양보하고 결과를 받는" 연산이다. 이 챕터에서는 await가 순차 실행을 만드는 방식과, `tokio::join!`/`try_join!`이 여러 Future를 동시에 진행시키는 방식을 비교한다. 또한 `std::thread::sleep`과 `tokio::time::sleep`이 런타임에 주는 영향이 얼마나 다른지 가상 시간(paused time)으로 실험한다.

모든 시간 비교 테스트는 `#[tokio::test(start_paused = true)]`와 Tokio의 가상 시간을 사용한다. 실제 벽시계 시간에 의존하지 않으므로 느린 머신에서도 결과가 안정적이다. 단, `std::thread::sleep`은 OS가 재우는 시간이라 가상 시간으로 제어할 수 없다는 점이 이 챕터의 핵심 관찰 중 하나다.

## 학습 목표

- .await가 현재 작업을 양보하고 Output을 꺼내는 연산임을 이해한다.
- 순차 await와 join!의 실행 시간 차이를 가상 시간으로 측정한다.
- try_join!이 첫 오류에서 나머지 Future를 취소한다는 것을 확인한다.
- tokio::time::sleep은 non-blocking이고 std::thread::sleep은 OS 스레드를 블로킹한다는 차이를 설명한다.
- 여러 비동기 호출을 동시에 시작하도록 코드를 바꿀 수 있다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 016 | await 기본 사용 | Beginner | Implementation | 3분 |
| 017 | Sequential Execution | Beginner | Behavioral Experiment | 6분 |
| 018 | 비동기 sleep | Beginner | Implementation | 5분 |
| 019 | std::thread::sleep과 tokio::time::sleep 비교 | Intermediate | Behavioral Experiment | 7분 |
| 020 | tokio::join! | Beginner | Implementation | 5분 |
| 021 | tokio::try_join! | Intermediate | Implementation | 7분 |
| 022 | 순차 실행을 동시 실행으로 변경 | Intermediate | Debugging | 8분 |

## 참고

`join!`은 Future들을 같은 태스크 안에서 동시에 진행시킨다. 별도 태스크(tokio::spawn)를 만들지 않는다는 점이 중요하며, 이 차이는 Chapter 03에서 다룬다.

## 공식 문서

- [tokio::join!](https://docs.rs/tokio/latest/tokio/macro.join.html)
- [tokio::try_join!](https://docs.rs/tokio/latest/tokio/macro.try_join.html)
- [tokio::time::sleep](https://docs.rs/tokio/latest/tokio/time/fn.sleep.html)
- [Tokio Tutorial - Spawning (join!)](https://tokio.rs/tokio/tutorial/spawning)
