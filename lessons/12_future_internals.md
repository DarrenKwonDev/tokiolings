# Chapter 12. Future Internals

지금까지는 Tokio가 Future를 poll해 주는 것을 당연하게 사용했다. 이 챕터에서는 Future를 직접 구현하고, `Context`와 `Waker`가 무엇을 하는지, `Pin`이 왜 필요한지, 그리고 executor가 어떻게 깨어난 태스크를 다시 poll하는지 직접 만들어 본다.

이 챕터의 코드는 가능한 한 **safe Rust**로 작성한다. unsafe 없이도 `std::task::Wake` 트레이트를 구현한 `Arc` 기반 Waker를 만들 수 있고, `PhantomPinned` + `Cell`로 `!Unpin` Future를 정의할 수 있다. 핵심 대비는 두 가지다.

1. `Poll::Pending`을 반환하는 Future는 반드시 필요한 시점에 `Waker`를 통해 다시 poll되어야 한다. Waker를 호출하지 않으면 executor는 그 태스크를 영원히 다시 실행하지 않는다.
2. Pending일 때마다 무조건 큐에 다시 넣는 busy polling은 CPU를 낭비하고, 작업이 실제로 준비되지 않은 상태에서 불필요한 poll을 반복한다. 올바른 executor는 Waker가 호출된 태스크만 다시 poll한다.

## 학습 목표

- Future 트레이트의 poll 시그니처와 Output 연관 타입을 직접 구현한다.
- Poll::Ready와 Poll::Pending의 의미, 그리고 Pending 시 Waker 등록의 필요성을 이해한다.
- Context/Waker를 저장하고 fire 시 깨우는 커스텀 Future를 구현한다.
- Pin과 PhantomPinned가 왜 필요한지, !Unpin 타입을 Box::pin으로 다루는 방법을 이해한다.
- std::thread::park/unpark와 Wake 기반 Waker로 안전한 block_on executor를 만든다.
- wake 기반 task queue executor를 구현하고 busy polling과의 차이를 poll 횟수로 확인한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 089 | Future trait 직접 구현 | Intermediate | Implementation | 8분 |
| 090 | Poll::Ready / Poll::Pending | Intermediate | Behavioral Experiment | 8분 |
| 091 | Context와 Waker | Advanced | Implementation | 15분 |
| 092 | Custom Future | Advanced | Implementation | 10분 |
| 093 | Pin과 Unpin 기초 | Advanced | Implementation | 12분 |
| 094 | 간단한 Executor | Advanced | Mini Project | 18분 |
| 095 | Task Queue 및 Wake-up 실험 | Challenge | Mini Project | 25분 |

## 참고

std::task::Wake 트레이트를 구현한 타입의 Arc로 Waker를 만들 수 있다. 이 챕터의 테스트는 Waker::noop()과 커스텀 counting Waker를 사용해 poll/wake 횟수를 결정적으로 검증한다. unsafe 코드는 사용하지 않는다.

## 공식 문서

- [std::future::Future](https://doc.rust-lang.org/std/future/trait.Future.html)
- [std::task::Poll](https://doc.rust-lang.org/std/task/enum.Poll.html)
- [std::task::Context](https://doc.rust-lang.org/std/task/struct.Context.html)
- [std::task::Waker](https://doc.rust-lang.org/std/task/struct.Waker.html)
- [std::task::Wake](https://doc.rust-lang.org/std/task/trait.Wake.html)
- [std::pin::Pin](https://doc.rust-lang.org/std/pin/struct.Pin.html)
- [Asynchronous Programming in Rust - Executors and Wakers](https://rust-lang.github.io/async-book/02_execution/02_future.html)
