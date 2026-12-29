# Chapter 01. Future Fundamentals

`async fn`을 호출하면 본문이 바로 실행되는 것이 아니라 **Future**라는 값이 만들어진다. 이 Future는 누군가 `.await`하거나 executor가 poll하기 전까지 아무 일도 하지 않는다. 이 챕터에서는 런타임 내부로 들어가기 전에 Future의 가장 기본적인 성질만 하나씩 분리해서 관찰한다.

각 문제는 하나의 개념만 다룬다. `async fn`의 반환값, 지연 실행(lazy execution), `Future::Output`, `async` 블록, 소유권, Future의 일회성 소비, 일반 함수와 async 함수의 차이를 순서대로 확인한다. 테스트는 `#[tokio::test]`로 실행되지만 여러분이 작성하는 코드는 대부분 런타임 API를 직접 호출하지 않는다.

## 학습 목표

- async fn 호출 결과가 Future이며 .await로 Output을 꺼낸다는 것을 설명한다.
- Future는 poll되기 전까지 부수 효과를 만들지 않는다(lazy)는 것을 관찰한다.
- async 블록이 지역 변수를 빌릴 수 있고, async move는 소유권을 가져간다는 것을 이해한다.
- 하나의 Future는 한 번만 완료될 수 있으며 재사용하려면 새로 만들어야 한다.
- 동기 함수와 async 함수의 실행 시점 차이를 구분한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 009 | async fn 호출과 반환값 | Beginner | Implementation | 3분 |
| 010 | Lazy Execution | Beginner | Behavioral Experiment | 5분 |
| 011 | Future의 Output | Beginner | Implementation | 4분 |
| 012 | async block | Beginner | Implementation | 4분 |
| 013 | Future와 소유권 | Intermediate | Implementation | 6분 |
| 014 | Future의 중복 사용 및 소비 | Intermediate | Compile Fix | 7분 |
| 015 | 일반 함수와 async 함수 비교 | Beginner | Behavioral Experiment | 5분 |

## 참고

Future는 값이다. 변수에 담을 수 있고, drop할 수 있고, 한 번만 완료될 수 있다. `.await`는 Future를 소비해서 결과가 준비될 때까지 현재 작업을 양보하는 문법이다.

## 공식 문서

- [std::future::Future](https://doc.rust-lang.org/std/future/trait.Future.html)
- [Asynchronous Programming in Rust](https://rust-lang.github.io/async-book/01_getting_started/04_async_await_primer.html)
- [Tokio Tutorial - Hello Tokio](https://tokio.rs/tokio/tutorial/hello-tokio)
