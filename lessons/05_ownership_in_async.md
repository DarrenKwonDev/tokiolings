# Chapter 05. Ownership in Async Rust

async 블록도 클로저처럼 주변 변수를 캡처한다. 기본적으로는 빌릴 수 있으면 빌리고, `async move`는 소유권을 Future 안으로 가져간다. `tokio::spawn`은 Future가 `'static + Send`일 것을 요구한다. 이 두 제약은 "태스크가 호출자보다 오래 살 수 있고, 다른 워커 스레드로 이동할 수 있다"는 런타임의 성질에서 나온다.

`Rc<T>`는 `!Send`이므로 spawn할 수 없지만, `current_thread` 런타임과 `LocalSet` 안에서는 `spawn_local`로 로컬 태스크를 만들 수 있다. 반대로 여러 스레드에서 공유하려면 `Arc<T>`를 사용한다. 이 챕터는 컴파일 오류 메시지를 읽고 소유권/스레드 경계를 조정하는 훈련이다.

## 학습 목표

- async 블록이 &mut 참조를 빌려 캡처하고 await 후 빌림을 끝낼 수 있음을 이해한다.
- async move로 Future가 캡처 값을 소유하게 만들어 'static을 만족시킨다.
- 빌린 &str을 spawn하려면 소유권을 먼저 확보해야 한다는 것을 이해한다.
- MutexGuard를 await 너머로 들고 가면 Future가 Send가 아니게 되는 이유를 설명한다.
- Rc는 LocalSet::spawn_local에서만, Arc는 spawn에서 사용한다는 차이를 설명한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 037 | async block의 캡처 | Intermediate | Implementation | 6분 |
| 038 | async move | Intermediate | Implementation | 6분 |
| 039 | 'static bound | Intermediate | Compile Fix | 7분 |
| 040 | Send bound | Intermediate | Compile Fix | 8분 |
| 041 | Rc와 await | Intermediate | Debugging | 7분 |
| 042 | Arc를 이용한 공유 | Intermediate | Implementation | 8분 |
| 043 | LocalSet과 spawn_local | Advanced | Implementation | 10분 |

## 참고

tokio::spawn의 제약은 Future + Send + 'static이다. 컴파일 오류에서 'borrowed data escapes', 'future cannot be sent between threads safely' 같은 메시지를 만나면 캡처한 값의 소유권과 타입을 먼저 의심하자.

## 공식 문서

- [Tokio Tutorial - Spawning: 'static and Send](https://tokio.rs/tokio/tutorial/spawning)
- [tokio::task::LocalSet](https://docs.rs/tokio/latest/tokio/task/struct.LocalSet.html)
- [tokio::task::spawn_local](https://docs.rs/tokio/latest/tokio/task/fn.spawn_local.html)
- [std::rc::Rc](https://doc.rust-lang.org/std/rc/struct.Rc.html)
