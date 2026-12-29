from ._base import ex

CHAPTER = {
    "code": "12",
    "title": "Future Internals",
    "dir": "12_future_internals",
    "summary": "Future 직접 구현, Poll, Context/Waker, Pin/!Unpin, 간단한 executor, wake 기반 task queue",
    "intro": """
지금까지는 Tokio가 Future를 poll해 주는 것을 당연하게 사용했다. 이 챕터에서는 Future를 직접 구현하고, `Context`와 `Waker`가 무엇을 하는지, `Pin`이 왜 필요한지, 그리고 executor가 어떻게 깨어난 태스크를 다시 poll하는지 직접 만들어 본다.

이 챕터의 코드는 가능한 한 **safe Rust**로 작성한다. unsafe 없이도 `std::task::Wake` 트레이트를 구현한 `Arc` 기반 Waker를 만들 수 있고, `PhantomPinned` + `Cell`로 `!Unpin` Future를 정의할 수 있다. 핵심 대비는 두 가지다.

1. `Poll::Pending`을 반환하는 Future는 반드시 필요한 시점에 `Waker`를 통해 다시 poll되어야 한다. Waker를 호출하지 않으면 executor는 그 태스크를 영원히 다시 실행하지 않는다.
2. Pending일 때마다 무조건 큐에 다시 넣는 busy polling은 CPU를 낭비하고, 작업이 실제로 준비되지 않은 상태에서 불필요한 poll을 반복한다. 올바른 executor는 Waker가 호출된 태스크만 다시 poll한다.
""",
    "goals": [
        "Future 트레이트의 poll 시그니처와 Output 연관 타입을 직접 구현한다.",
        "Poll::Ready와 Poll::Pending의 의미, 그리고 Pending 시 Waker 등록의 필요성을 이해한다.",
        "Context/Waker를 저장하고 fire 시 깨우는 커스텀 Future를 구현한다.",
        "Pin과 PhantomPinned가 왜 필요한지, !Unpin 타입을 Box::pin으로 다루는 방법을 이해한다.",
        "std::thread::park/unpark와 Wake 기반 Waker로 안전한 block_on executor를 만든다.",
        "wake 기반 task queue executor를 구현하고 busy polling과의 차이를 poll 횟수로 확인한다.",
    ],
    "notes": "std::task::Wake 트레이트를 구현한 타입의 Arc로 Waker를 만들 수 있다. 이 챕터의 테스트는 Waker::noop()과 커스텀 counting Waker를 사용해 poll/wake 횟수를 결정적으로 검증한다. unsafe 코드는 사용하지 않는다.",
    "docs": [
        ("std::future::Future", "https://doc.rust-lang.org/std/future/trait.Future.html"),
        ("std::task::Poll", "https://doc.rust-lang.org/std/task/enum.Poll.html"),
        ("std::task::Context", "https://doc.rust-lang.org/std/task/struct.Context.html"),
        ("std::task::Waker", "https://doc.rust-lang.org/std/task/struct.Waker.html"),
        ("std::task::Wake", "https://doc.rust-lang.org/std/task/trait.Wake.html"),
        ("std::pin::Pin", "https://doc.rust-lang.org/std/pin/struct.Pin.html"),
        ("Asynchronous Programming in Rust - Executors and Wakers", "https://rust-lang.github.io/async-book/02_execution/02_future.html"),
    ],
}

EXERCISES = [
    ex(
        id="089", slug="implement_future", title="Future trait 직접 구현", difficulty="Intermediate", kind="Implementation", time_minutes=8,
        objective="ReadyOnce<T>에 Future 트레이트를 직접 구현해 첫 poll에서 값을 반환하고, 완료 후 재poll은 panic하게 한다.",
        theory="Future 트레이트는 연관 타입 Output과 fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output> 하나로 이루어진다. ReadyOnce<T>는 Option<T>에 값을 담아 두고 첫 poll에서 take해 Poll::Ready로 반환한다. 이미 값이 없으면 완료된 Future를 다시 poll한 것이므로 panic한다.",
        apis=["impl Future for ReadyOnce<T>", "Pin<&mut Self>", "Context<'_>", "Poll::Ready", "Option::take"],
        requirements=["impl<T: Unpin> Future for ReadyOnce<T>를 구현하시오.", "첫 poll에서 value.take()의 값을 Poll::Ready로 반환하시오.", "값이 이미 소비된 뒤 다시 poll되면 panic하시오."],
        constraints=["함수/타입 시그니처를 변경하지 마시오.", "unsafe를 사용하지 마시오."],
        tests=["resolves_with_value", "works_with_non_copy_values", "panics_when_polled_again"],
        stub="""
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct ReadyOnce<T> {
    value: Option<T>,
}

impl<T> ReadyOnce<T> {
    pub fn new(value: T) -> Self {
        Self { value: Some(value) }
    }
}

impl<T: Unpin> Future for ReadyOnce<T> {
    type Output = T;

    fn poll(mut self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<T> {
        todo!()
    }
}
""",
        solution=r"""
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct ReadyOnce<T> {
    value: Option<T>,
}

impl<T> ReadyOnce<T> {
    pub fn new(value: T) -> Self {
        Self { value: Some(value) }
    }
}

impl<T: Unpin> Future for ReadyOnce<T> {
    type Output = T;

    fn poll(mut self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<T> {
        match self.value.take() {
            Some(value) => Poll::Ready(value),
            None => panic!("ReadyOnce polled after completion"),
        }
    }
}
""",
        wrong=r"""
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct ReadyOnce<T> {
    value: Option<T>,
}

impl<T> ReadyOnce<T> {
    pub fn new(value: T) -> Self {
        Self { value: Some(value) }
    }
}

impl<T: Unpin> Future for ReadyOnce<T> {
    type Output = T;

    fn poll(self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<T> {
        // Wrong: never resolves.
        Poll::Pending
    }
}
""",
        test=r"""
use exercise::ReadyOnce;
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll, Waker};

fn poll_once<F: Future + Unpin>(future: &mut F) -> Poll<F::Output> {
    let mut cx = Context::from_waker(Waker::noop());
    Pin::new(future).poll(&mut cx)
}

#[test]
fn resolves_with_value() {
    let mut future = ReadyOnce::new(42);
    assert_eq!(poll_once(&mut future), Poll::Ready(42));
}

#[test]
fn works_with_non_copy_values() {
    let mut future = ReadyOnce::new(String::from("ready"));
    assert_eq!(poll_once(&mut future), Poll::Ready("ready".to_string()));
}

#[test]
fn panics_when_polled_again() {
    let mut future = ReadyOnce::new(7);
    assert_eq!(poll_once(&mut future), Poll::Ready(7));
    let second = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| poll_once(&mut future)));
    assert!(second.is_err(), "polling a completed ReadyOnce must panic");
}
""",
        hints=[
            "Future의 poll은 Pin<&mut Self>와 Context를 받아 Poll<Output>을 반환한다. ReadyOnce는 Option<T>에서 값을 꺼내면 된다.",
            "T: Unpin이므로 Pin<&mut Self>에서 get_mut() 또는 DerefMut로 &mut Self를 얻을 수 있다. self.value.take()가 Some이면 Poll::Ready, None이면 panic!.",
            "1) match self.value.take() 2) Some(v) => Poll::Ready(v) 3) None => panic!(\"polled after completion\").",
        ],
        learned="Future 트레이트를 직접 구현해 poll의 입력(Pin, Context)과 출력(Poll<Output>)을 다루는 방법을 익혔다.",
        why="ReadyOnce는 첫 poll에서 Option::take로 값을 꺼내 Poll::Ready를 반환한다. take 이후 None이 남으므로 두 번째 poll에서는 panic한다. 값이 이동하므로 T가 Copy가 아니어도 된다.",
        compiler="T: Unpin이므로 Pin<&mut ReadyOnce<T>>에서 &mut Self를 안전하게 얻을 수 있다. Future 구현이 Output=T를 명시한다.",
        runtime="이 Future는 스스로 Pending을 반환하지 않으므로 Waker가 필요 없다. executor가 한 번 poll하면 즉시 완료된다. 완료된 Future를 다시 poll하는 것은 계약 위반이다.",
        mistakes=["완료 후 다시 poll해도 같은 값을 반환하게 만드는 경우(일회성 계약 위반)", "Poll::Pending을 반환하면서 Waker를 등록하지 않는 경우(영원히 완료되지 않음)", "Pin된 값을 함부로 move하려는 경우"],
        real_world="tokio::sync::oneshot::Receiver, JoinHandle, ready future 등 대부분의 비동기 primitive가 내부에 이런 상태 기계를 가지고 있다. 직접 구현해 보면 Future가 마법이 아니라 평범한 상태 기계라는 감이 온다.",
    ),
    ex(
        id="090", slug="poll_ready_pending", title="Poll::Ready / Poll::Pending", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=8,
        objective="Countdown Future가 Pending을 반환할 때마다 waker.wake_by_ref()를 호출하고, 정확히 n번 Pending 후 Ready가 되는 것을 확인한다.",
        theory="poll이 Poll::Pending을 반환할 때 Future는 '아직 준비되지 않았다'고 말한다. 이때 다시 poll받으려면 Context의 Waker를 통해 '준비되면 깨워 달라'고 등록하거나, 즉시 다시 poll받아야 함을 wake_by_ref()로 알려야 한다. Countdown은 남은 횟수가 0보다 크면 1 감소시키고 wake_by_ref() 후 Pending, 0이면 Ready를 반환한다.",
        apis=["Poll::Ready", "Poll::Pending", "Waker::wake_by_ref", "std::task::Wake", "count polls"],
        requirements=["Countdown::new(n)은 remaining=n인 Future를 만드시오.", "poll에서 remaining == 0이면 Poll::Ready(\"liftoff\")를 반환하시오.", "remaining > 0이면 remaining을 1 감소시키고 cx.waker().wake_by_ref()를 호출한 뒤 Poll::Pending을 반환하시오."],
        constraints=["함수/타입 시그니처를 변경하지 마시오.", "unsafe를 사용하지 마시오."],
        tests=["zero_is_immediately_ready", "counts_down_across_polls", "wakes_on_each_pending_poll"],
        stub="""
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct Countdown {
    remaining: u32,
}

impl Countdown {
    pub fn new(remaining: u32) -> Self {
        Self { remaining }
    }
}

impl Future for Countdown {
    type Output = &'static str;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<&'static str> {
        todo!()
    }
}
""",
        solution=r"""
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct Countdown {
    remaining: u32,
}

impl Countdown {
    pub fn new(remaining: u32) -> Self {
        Self { remaining }
    }
}

impl Future for Countdown {
    type Output = &'static str;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<&'static str> {
        if self.remaining == 0 {
            Poll::Ready("liftoff")
        } else {
            self.remaining -= 1;
            cx.waker().wake_by_ref();
            Poll::Pending
        }
    }
}
""",
        wrong=r"""
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct Countdown {
    remaining: u32,
}

impl Countdown {
    pub fn new(remaining: u32) -> Self {
        Self { remaining }
    }
}

impl Future for Countdown {
    type Output = &'static str;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<&'static str> {
        // Wrong: reaches Ready one poll too early and does not wake when it becomes ready next.
        if self.remaining <= 1 {
            self.remaining = 0;
            Poll::Ready("liftoff")
        } else {
            self.remaining -= 1;
            cx.waker().wake_by_ref();
            Poll::Pending
        }
    }
}
""",
        test=r"""
use exercise::Countdown;
use std::future::Future;
use std::pin::Pin;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};

struct CountingWaker(AtomicUsize);

impl Wake for CountingWaker {
    fn wake(self: Arc<Self>) {
        self.0.fetch_add(1, Ordering::SeqCst);
    }
    fn wake_by_ref(self: &Arc<Self>) {
        self.0.fetch_add(1, Ordering::SeqCst);
    }
}

fn poll_with<F: Future + Unpin>(future: &mut F, waker: &Waker) -> Poll<F::Output> {
    let mut cx = Context::from_waker(waker);
    Pin::new(future).poll(&mut cx)
}

#[test]
fn zero_is_immediately_ready() {
    let counter = Arc::new(CountingWaker(AtomicUsize::new(0)));
    let waker = Waker::from(Arc::clone(&counter));
    let mut countdown = Countdown::new(0);
    assert!(matches!(poll_with(&mut countdown, &waker), Poll::Ready("liftoff")));
    assert_eq!(counter.0.load(Ordering::SeqCst), 0);
}

#[test]
fn counts_down_across_polls() {
    let counter = Arc::new(CountingWaker(AtomicUsize::new(0)));
    let waker = Waker::from(Arc::clone(&counter));
    let mut countdown = Countdown::new(3);
    assert!(matches!(poll_with(&mut countdown, &waker), Poll::Pending));
    assert!(matches!(poll_with(&mut countdown, &waker), Poll::Pending));
    assert!(matches!(poll_with(&mut countdown, &waker), Poll::Pending));
    assert!(matches!(poll_with(&mut countdown, &waker), Poll::Ready("liftoff")));
    assert_eq!(counter.0.load(Ordering::SeqCst), 3, "one wake per pending poll");
}

#[test]
fn wakes_on_each_pending_poll() {
    let counter = Arc::new(CountingWaker(AtomicUsize::new(0)));
    let waker = Waker::from(Arc::clone(&counter));
    let mut countdown = Countdown::new(2);
    assert!(matches!(poll_with(&mut countdown, &waker), Poll::Pending));
    assert_eq!(counter.0.load(Ordering::SeqCst), 1);
    assert!(matches!(poll_with(&mut countdown, &waker), Poll::Pending));
    assert_eq!(counter.0.load(Ordering::SeqCst), 2);
    assert!(matches!(poll_with(&mut countdown, &waker), Poll::Ready("liftoff")));
    assert_eq!(counter.0.load(Ordering::SeqCst), 2);
}
""",
        hints=[
            "poll에서 remaining이 0인지 먼저 확인한다. 0이면 Ready, 아니면 remaining을 줄이고 Pending을 반환한다.",
            "Pending을 반환하기 전에 cx.waker().wake_by_ref()를 호출해야 다음 poll을 받을 수 있다. 순서는 remaining 감소 → wake_by_ref → Poll::Pending.",
            "1) if self.remaining == 0 { return Poll::Ready(\"liftoff\"); } 2) self.remaining -= 1; 3) cx.waker().wake_by_ref(); 4) Poll::Pending.",
        ],
        learned="Pending을 반환하는 Future는 Waker를 통해 자신을 다시 poll해 달라고 알려야 하며, Countdown이 정확히 remaining번 Pending 후 Ready가 되는 상태 기계임을 확인했다.",
        why="remaining=3이면 poll마다 3→2, 2→1, 1→0으로 감소하며 세 번 Pending과 wake를 반복한다. 다음 poll에서 remaining이 0이므로 Ready(\"liftoff\")를 반환한다. wake_by_ref는 Waker를 소비하지 않고 재사용한다.",
        compiler="Countdown은 Unpin이므로 Pin<&mut Self>에서 필드를 안전하게 수정할 수 있다. wake_by_ref는 &Waker를 받으므로 Context의 Waker를 복제하지 않고 호출할 수 있다.",
        runtime="실제 executor는 wake_by_ref 호출을 받으면 이 태스크를 실행 큐에 다시 넣는다. 아무도 wake하지 않으면 Pending된 태스크는 다시 poll되지 않는다.",
        mistakes=["Pending을 반환하면서 wake를 호출하지 않아 영원히 완료되지 않는 경우", "wake를 호출한 뒤 Ready를 반환해 불필요한 재스케줄을 만드는 경우", "remaining을 감소시키지 않아 무한히 Pending인 경우"],
        real_world="tokio::time::Sleep은 타이머가 만료될 때 Waker를 호출하고, mpsc Receiver는 메시지가 도착할 때 Waker를 호출한다. 모든 비동기 primitive의 핵심은 이 'Pending + Waker 등록' 계약이다.",
    ),
    ex(
        id="091", slug="context_waker", title="Context와 Waker", difficulty="Advanced", kind="Implementation", time_minutes=15,
        objective="Waker를 저장하고 fire() 시 저장된 Waker를 깨우는 Signal/SignalFuture를 safe Rust로 구현한다.",
        theory="Context는 현재 poll을 수행하는 executor의 Waker를 담고 있다. Future가 Pending을 반환할 때 나중에 다시 poll받으려면 cx.waker().clone()을 저장해 두고, 외부 이벤트가 발생했을 때 그 Waker의 wake()를 호출해야 한다. Signal은 Arc<Mutex<State>>를 공유해 fire()가 fired 횟수를 증가시키고 저장된 Waker를 꺼내 wake()한다. SignalFuture의 poll은 fired > 0이면 Poll::Ready(fired)를, 아니면 Waker를 저장하고 Pending을 반환한다. fire()는 lock을 놓은 뒤 wake()를 호출해 lock 중 재진입을 피한다.",
        apis=["Context::waker", "Waker::clone", "Waker::wake", "std::sync::Mutex", "std::task::Wake"],
        requirements=["Signal::new는 fired=0, waker=None인 상태를 만드시오.", "future()는 같은 상태를 공유하는 SignalFuture를 반환하시오.", "fire()는 fired를 1 증가시키고 저장된 Waker가 있으면 꺼내 wake()를 호출하시오.", "SignalFuture::poll은 fired > 0이면 Poll::Ready(fired), 아니면 cx.waker().clone()을 저장하고 Poll::Pending을 반환하시오."],
        constraints=["공개 타입/메서드 시그니처를 변경하지 마시오.", "unsafe를 사용하지 마시오."],
        tests=["fires_before_poll_is_ready", "storing_waker_does_not_wake_early", "fire_wakes_and_resolves"],
        stub="""
use std::future::Future;
use std::pin::Pin;
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Waker};

#[derive(Default)]
struct SignalState {
    fired: u32,
    waker: Option<Waker>,
}

#[derive(Clone)]
pub struct Signal {
    state: Arc<Mutex<SignalState>>,
}

pub struct SignalFuture {
    state: Arc<Mutex<SignalState>>,
}

impl Signal {
    pub fn new() -> Self {
        Self {
            state: Arc::new(Mutex::new(SignalState::default())),
        }
    }

    pub fn future(&self) -> SignalFuture {
        todo!()
    }

    pub fn fire(&self) {
        todo!()
    }
}

impl Future for SignalFuture {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        todo!()
    }
}
""",
        solution=r"""
use std::future::Future;
use std::pin::Pin;
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Waker};

#[derive(Default)]
struct SignalState {
    fired: u32,
    waker: Option<Waker>,
}

#[derive(Clone)]
pub struct Signal {
    state: Arc<Mutex<SignalState>>,
}

pub struct SignalFuture {
    state: Arc<Mutex<SignalState>>,
}

impl Signal {
    pub fn new() -> Self {
        Self {
            state: Arc::new(Mutex::new(SignalState::default())),
        }
    }

    pub fn future(&self) -> SignalFuture {
        SignalFuture {
            state: Arc::clone(&self.state),
        }
    }

    pub fn fire(&self) {
        let waker = {
            let mut state = self.state.lock().expect("signal state poisoned");
            state.fired += 1;
            state.waker.take()
        };
        // Wake outside the lock to avoid holding it during arbitrary waker code.
        if let Some(waker) = waker {
            waker.wake();
        }
    }
}

impl Future for SignalFuture {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        let mut state = self.state.lock().expect("signal state poisoned");
        if state.fired > 0 {
            Poll::Ready(state.fired)
        } else {
            state.waker = Some(cx.waker().clone());
            Poll::Pending
        }
    }
}
""",
        wrong=r"""
use std::future::Future;
use std::pin::Pin;
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Waker};

#[derive(Default)]
struct SignalState {
    fired: u32,
    waker: Option<Waker>,
}

#[derive(Clone)]
pub struct Signal {
    state: Arc<Mutex<SignalState>>,
}

pub struct SignalFuture {
    state: Arc<Mutex<SignalState>>,
}

impl Signal {
    pub fn new() -> Self {
        Self {
            state: Arc::new(Mutex::new(SignalState::default())),
        }
    }

    pub fn future(&self) -> SignalFuture {
        SignalFuture { state: Arc::clone(&self.state) }
    }

    pub fn fire(&self) {
        // Wrong: updates the count but never wakes the stored waker.
        let mut state = self.state.lock().unwrap();
        state.fired += 1;
    }
}

impl Future for SignalFuture {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        let mut state = self.state.lock().unwrap();
        if state.fired > 0 {
            Poll::Ready(state.fired)
        } else {
            state.waker = Some(cx.waker().clone());
            Poll::Pending
        }
    }
}
""",
        test=r"""
use exercise::Signal;
use std::future::Future;
use std::pin::Pin;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};

struct FlagWaker(AtomicBool);

impl Wake for FlagWaker {
    fn wake(self: Arc<Self>) {
        self.0.store(true, Ordering::SeqCst);
    }
    fn wake_by_ref(self: &Arc<Self>) {
        self.0.store(true, Ordering::SeqCst);
    }
}

fn poll_signal(future: &mut std::pin::Pin<Box<dyn Future<Output = u32> + '_>>, waker: &Waker) -> Poll<u32> {
    let mut cx = Context::from_waker(waker);
    future.as_mut().poll(&mut cx)
}

#[test]
fn fires_before_poll_is_ready() {
    let signal = Signal::new();
    signal.fire();
    signal.fire();
    let flag = Arc::new(FlagWaker(AtomicBool::new(false)));
    let waker = Waker::from(Arc::clone(&flag));
    let mut future: Pin<Box<dyn Future<Output = u32>>> = Box::pin(signal.future());
    assert_eq!(poll_signal(&mut future, &waker), Poll::Ready(2));
    assert!(!flag.0.load(Ordering::SeqCst), "an already-ready future should not wake");
}

#[test]
fn storing_waker_does_not_wake_early() {
    let signal = Signal::new();
    let flag = Arc::new(FlagWaker(AtomicBool::new(false)));
    let waker = Waker::from(Arc::clone(&flag));
    let mut future: Pin<Box<dyn Future<Output = u32>>> = Box::pin(signal.future());
    assert_eq!(poll_signal(&mut future, &waker), Poll::Pending);
    assert!(!flag.0.load(Ordering::SeqCst), "Pending alone must not call wake");
}

#[test]
fn fire_wakes_and_resolves() {
    let signal = Signal::new();
    let flag = Arc::new(FlagWaker(AtomicBool::new(false)));
    let waker = Waker::from(Arc::clone(&flag));
    let mut future: Pin<Box<dyn Future<Output = u32>>> = Box::pin(signal.future());
    assert_eq!(poll_signal(&mut future, &waker), Poll::Pending);
    signal.fire();
    assert!(flag.0.load(Ordering::SeqCst), "fire() must wake the stored waker");
    assert_eq!(poll_signal(&mut future, &waker), Poll::Ready(1));
}
""",
        hints=[
            "Signal과 SignalFuture가 같은 Arc<Mutex<SignalState>>를 공유해야 한다. future()는 Arc::clone한 state로 SignalFuture를 만든다.",
            "fire()에서는 lock 안에서 state.fired += 1; state.waker.take()를 하고 lock을 놓은 뒤 waker.wake()를 호출한다. poll에서는 state.fired > 0이면 Ready(fired), 아니면 state.waker = Some(cx.waker().clone()) 후 Pending.",
            "1) future: SignalFuture { state: Arc::clone(&self.state) } 2) fire: lock → fired+1 → take waker → unlock → wake 3) poll: lock → fired>0 ? Ready : store waker + Pending.",
        ],
        learned="Future가 Pending을 반환할 때 Context의 Waker를 저장하고, 외부 이벤트가 발생하면 그 Waker를 wake해 다시 poll되게 하는 것이 비동기 알림의 기본 메커니즘이다.",
        why="첫 poll에서 fired=0이므로 Waker를 저장하고 Pending을 반환한다. fire()가 fired를 1로 만들고 저장된 Waker를 꺼내 wake()를 호출하면 executor가 이 Future를 다시 poll한다. 두 번째 poll에서는 fired=1이라 Ready(1)을 반환한다. fire가 먼저 호출되면 첫 poll부터 Ready(2)다.",
        compiler="SignalState는 Mutex로 보호되어 Arc 공유가 안전하다. Pin<&mut SignalFuture>에서 필드를 읽기만 하므로 Unpin이 자동 구현된다. Wake를 구현한 Arc<FlagWaker>가 Waker로 변환된다.",
        runtime="Waker::wake는 executor가 정의한 코드를 실행한다. 테스트에서는 AtomicBool을 세우고, Tokio에서는 태스크를 실행 큐에 다시 넣는다. wake는 어느 스레드에서 호출해도 된다.",
        mistakes=["Waker를 저장하지 않아 Pending 후 영원히 다시 poll되지 않는 경우", "lock을 잡은 채 waker.wake()를 호출해 waker 구현이 같은 lock을 잡으면 deadlock이 나는 경우", "fire에서 Waker를 take하지 않아 같은 Waker를 중복 wake하는 경우", "fired 횟수를 무시하고 bool만 두어 여러 번의 fire를 잃는 경우"],
        real_world="oneshot, Notify, mpsc, Mutex, 타이머 등 거의 모든 비동기 primitive 내부에 이와 같은 '상태 + 저장된 Waker' 패턴이 있다. tokio_util::sync::CancellationToken도 내부적으로 유사한 알림 구조를 사용한다.",
    ),
    ex(
        id="092", slug="custom_future", title="Custom Future", difficulty="Advanced", kind="Implementation", time_minutes=10,
        objective="첫 poll에서 wake_by_ref() 후 Pending, 두 번째 poll에서 값을 반환하는 YieldThenValue<T> Future를 구현한다.",
        theory="커스텀 Future는 상태 필드(yielded)와 Option<T> 값을 가진다. 첫 poll에서는 yielded를 true로 바꾸고 cx.waker().wake_by_ref()로 즉시 재스케줄을 요청한 뒤 Pending을 반환한다. 두 번째 poll에서는 value.take()의 값을 Ready로 반환한다. 이는 '한 번 양보한 뒤 값을 내놓는' Future로, async 블록의 .await 양보를 아주 단순화한 모델이다.",
        apis=["Future::poll", "Waker::wake_by_ref", "state machine fields", "Option::take"],
        requirements=["impl<T: Unpin> Future for YieldThenValue<T>를 구현하시오.", "첫 poll에서는 yielded=true, cx.waker().wake_by_ref(), Poll::Pending을 반환하시오.", "두 번째 poll에서는 value.take()의 값을 Poll::Ready로 반환하시오."],
        constraints=["함수/타입 시그니처를 변경하지 마시오.", "unsafe를 사용하지 마시오."],
        tests=["first_poll_pends_and_wakes_once", "returns_non_copy_value", "manual_drive_completes"],
        stub="""
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct YieldThenValue<T> {
    value: Option<T>,
    yielded: bool,
}

impl<T> YieldThenValue<T> {
    pub fn new(value: T) -> Self {
        Self {
            value: Some(value),
            yielded: false,
        }
    }
}

impl<T: Unpin> Future for YieldThenValue<T> {
    type Output = T;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<T> {
        todo!()
    }
}
""",
        solution=r"""
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct YieldThenValue<T> {
    value: Option<T>,
    yielded: bool,
}

impl<T> YieldThenValue<T> {
    pub fn new(value: T) -> Self {
        Self {
            value: Some(value),
            yielded: false,
        }
    }
}

impl<T: Unpin> Future for YieldThenValue<T> {
    type Output = T;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<T> {
        if !self.yielded {
            self.yielded = true;
            cx.waker().wake_by_ref();
            Poll::Pending
        } else {
            match self.value.take() {
                Some(value) => Poll::Ready(value),
                None => panic!("YieldThenValue polled after completion"),
            }
        }
    }
}
""",
        wrong=r"""
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct YieldThenValue<T> {
    value: Option<T>,
    yielded: bool,
}

impl<T> YieldThenValue<T> {
    pub fn new(value: T) -> Self {
        Self {
            value: Some(value),
            yielded: false,
        }
    }
}

impl<T: Unpin> Future for YieldThenValue<T> {
    type Output = T;

    fn poll(mut self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<T> {
        // Wrong: returns Pending on the first poll without waking, so an executor
        // that relies on wake-ups never polls it again.
        if !self.yielded {
            self.yielded = true;
            Poll::Pending
        } else {
            Poll::Ready(self.value.take().unwrap())
        }
    }
}
""",
        test=r"""
use exercise::YieldThenValue;
use std::future::Future;
use std::pin::Pin;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};

struct CountingWaker(AtomicUsize);

impl Wake for CountingWaker {
    fn wake(self: Arc<Self>) {
        self.0.fetch_add(1, Ordering::SeqCst);
    }
    fn wake_by_ref(self: &Arc<Self>) {
        self.0.fetch_add(1, Ordering::SeqCst);
    }
}

fn poll_with<F: Future + Unpin>(future: &mut F, waker: &Waker) -> Poll<F::Output> {
    let mut cx = Context::from_waker(waker);
    Pin::new(future).poll(&mut cx)
}

#[test]
fn first_poll_pends_and_wakes_once() {
    let counter = Arc::new(CountingWaker(AtomicUsize::new(0)));
    let waker = Waker::from(Arc::clone(&counter));
    let mut future = YieldThenValue::new(42);
    assert_eq!(poll_with(&mut future, &waker), Poll::Pending);
    assert_eq!(counter.0.load(Ordering::SeqCst), 1, "must request a wake-up");
    assert_eq!(poll_with(&mut future, &waker), Poll::Ready(42));
    assert_eq!(counter.0.load(Ordering::SeqCst), 1);
}

#[test]
fn returns_non_copy_value() {
    let counter = Arc::new(CountingWaker(AtomicUsize::new(0)));
    let waker = Waker::from(Arc::clone(&counter));
    let mut future = YieldThenValue::new(String::from("value"));
    assert!(matches!(poll_with(&mut future, &waker), Poll::Pending));
    assert_eq!(poll_with(&mut future, &waker), Poll::Ready("value".to_string()));
}

#[test]
fn manual_drive_completes() {
    let counter = Arc::new(CountingWaker(AtomicUsize::new(0)));
    let waker = Waker::from(Arc::clone(&counter));
    let mut future = YieldThenValue::new(99u32);
    let mut polls = 0;
    let result = loop {
        polls += 1;
        assert!(polls <= 5, "future did not resolve in a bounded number of polls");
        if let Poll::Ready(value) = poll_with(&mut future, &waker) {
            break value;
        }
    };
    assert_eq!(result, 99);
    assert_eq!(polls, 2);
    assert_eq!(counter.0.load(Ordering::SeqCst), 1);
}
""",
        hints=[
            "yielded가 false이면 첫 poll이다. yielded를 true로 바꾸고 wake_by_ref로 재스케줄을 요청한 뒤 Pending을 반환한다.",
            "두 번째 poll에서는 yielded가 true이므로 value.take()의 값을 Ready로 반환한다. wake_by_ref()는 cx.waker()를 통해 호출한다.",
            "1) if !self.yielded { self.yielded=true; cx.waker().wake_by_ref(); return Poll::Pending; } 2) Poll::Ready(self.value.take().expect(...)).",
        ],
        learned="커스텀 Future가 상태 필드와 Waker를 사용해 스스로 다음 poll을 예약하는 방법을 익혔다. Pending만 반환하고 wake하지 않으면 wake 기반 executor는 그 Future를 영원히 다시 poll하지 않는다.",
        why="첫 poll은 yielded를 true로 만들고 wake_by_ref로 executor 큐에 자신을 다시 넣은 뒤 Pending을 반환한다. 두 번째 poll에서 value를 take해 Ready로 반환한다. wake 호출이 없으면 이 Future는 Pending 상태로 영원히 남는다.",
        compiler="T: Unpin이므로 Pin<&mut Self>에서 &mut 필드에 접근할 수 있다. wake_by_ref는 Waker를 소비하지 않으므로 같은 Waker를 나중에 다시 쓸 수 있다.",
        runtime="wake_by_ref 호출은 테스트의 counting waker에서 횟수만 세고, 실제 Tokio executor라면 이 태스크를 실행 큐에 넣는다. wake가 없으면 Pending Future는 다시 poll되지 않는다.",
        mistakes=["Pending을 반환하면서 wake를 호출하지 않는 경우", "매 poll마다 wake를 호출해 영원히 Pending인 경우", "완료 후 value.take().unwrap()을 호출해 재poll 시 panic 메시지가 불명확한 경우"],
        real_world="tokio::task::yield_now와 유사한 '한 번 양보' Future나, 동기 채널에서 이벤트를 기다리는 브리지 Future를 만들 때 이 구조를 사용한다. Waker를 저장·호출하는 규율이 async 생태계 전체를 지탱한다.",
    ),
    ex(
        id="093", slug="pin_unpin", title="Pin과 Unpin 기초", difficulty="Advanced", kind="Implementation", time_minutes=12,
        objective="PhantomPinned로 !Unpin인 Future를 정의하고, Box::pin으로 고정한 뒤 Cell을 통해 상태를 갱신한다.",
        theory="Pin<P>는 '이 값은 더 이상 이동하지 않는다'는 계약을 타입으로 감싼다. Unpin인 타입은 이동해도 안전하므로 Pin<&mut T>에서 &mut T를 꺼낼 수 있지만, PhantomPinned 필드를 가진 타입은 !Unpin이므로 그럴 수 없다. !Unpin Future를 poll할 때 내부 상태를 바꾸려면 unsafe 없이 Cell/UnsafeCell 같은 interior mutability를 사용하거나 핀 프로젝션 라이브러리를 쓴다. 여기서는 Cell<u32>로 남은 횟수를 갱신하는 PinnedCountdown을 만든다.",
        apis=["std::pin::Pin", "std::marker::PhantomPinned", "std::cell::Cell", "Box::pin", "Pin::as_mut"],
        requirements=["PinnedCountdown::new(start)는 remaining=start, _pin=PhantomPinned인 값을 만드시오.", "poll에서 remaining == 0이면 Poll::Ready(0)을 반환하시오.", "remaining > 0이면 remaining을 1 감소시키고 wake_by_ref() 후 Poll::Pending을 반환하시오."],
        constraints=["구조체 필드와 함수 시그니처를 변경하지 마시오.", "unsafe를 사용하지 마시오."],
        tests=["counts_down_while_pinned", "zero_ready_immediately", "wakes_for_each_pending_poll"],
        stub="""
use std::cell::Cell;
use std::future::Future;
use std::marker::PhantomPinned;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct PinnedCountdown {
    remaining: Cell<u32>,
    _pin: PhantomPinned,
}

impl PinnedCountdown {
    pub fn new(start: u32) -> Self {
        todo!()
    }
}

impl Future for PinnedCountdown {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        todo!()
    }
}
""",
        solution=r"""
use std::cell::Cell;
use std::future::Future;
use std::marker::PhantomPinned;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct PinnedCountdown {
    remaining: Cell<u32>,
    _pin: PhantomPinned,
}

impl PinnedCountdown {
    pub fn new(start: u32) -> Self {
        Self {
            remaining: Cell::new(start),
            _pin: PhantomPinned,
        }
    }
}

impl Future for PinnedCountdown {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        // Pin<&mut Self> derefs to &Self; Cell lets us mutate through a shared reference.
        let remaining = self.remaining.get();
        if remaining == 0 {
            Poll::Ready(0)
        } else {
            self.remaining.set(remaining - 1);
            cx.waker().wake_by_ref();
            Poll::Pending
        }
    }
}
""",
        wrong=r"""
use std::cell::Cell;
use std::future::Future;
use std::marker::PhantomPinned;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct PinnedCountdown {
    remaining: Cell<u32>,
    _pin: PhantomPinned,
}

impl PinnedCountdown {
    pub fn new(start: u32) -> Self {
        Self {
            remaining: Cell::new(start),
            _pin: PhantomPinned,
        }
    }
}

impl Future for PinnedCountdown {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<u32> {
        // Wrong: reports the initial value immediately instead of counting down.
        Poll::Ready(self.remaining.get())
    }
}
""",
        test=r"""
use exercise::PinnedCountdown;
use std::future::Future;
use std::pin::Pin;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};

struct CountingWaker(AtomicUsize);

impl Wake for CountingWaker {
    fn wake(self: Arc<Self>) {
        self.0.fetch_add(1, Ordering::SeqCst);
    }
    fn wake_by_ref(self: &Arc<Self>) {
        self.0.fetch_add(1, Ordering::SeqCst);
    }
}

#[test]
fn counts_down_while_pinned() {
    let counter = Arc::new(CountingWaker(AtomicUsize::new(0)));
    let waker = Waker::from(Arc::clone(&counter));
    let mut cx = Context::from_waker(&waker);
    let mut future = Box::pin(PinnedCountdown::new(2));
    assert_eq!(future.as_mut().poll(&mut cx), Poll::Pending);
    assert_eq!(future.as_mut().poll(&mut cx), Poll::Pending);
    assert_eq!(future.as_mut().poll(&mut cx), Poll::Ready(0));
}

#[test]
fn zero_ready_immediately() {
    let counter = Arc::new(CountingWaker(AtomicUsize::new(0)));
    let waker = Waker::from(Arc::clone(&counter));
    let mut cx = Context::from_waker(&waker);
    let mut future = Box::pin(PinnedCountdown::new(0));
    assert_eq!(future.as_mut().poll(&mut cx), Poll::Ready(0));
    assert_eq!(counter.0.load(Ordering::SeqCst), 0);
}

#[test]
fn wakes_for_each_pending_poll() {
    let counter = Arc::new(CountingWaker(AtomicUsize::new(0)));
    let waker = Waker::from(Arc::clone(&counter));
    let mut cx = Context::from_waker(&waker);
    let mut future = Box::pin(PinnedCountdown::new(3));
    for expected_wakes in 1..=3 {
        assert_eq!(future.as_mut().poll(&mut cx), Poll::Pending);
        assert_eq!(counter.0.load(Ordering::SeqCst), expected_wakes);
    }
    assert_eq!(future.as_mut().poll(&mut cx), Poll::Ready(0));
    assert_eq!(counter.0.load(Ordering::SeqCst), 3);
}
""",
        hints=[
            "PinnedCountdown은 PhantomPinned 때문에 !Unpin이다. Pin<&mut Self>를 &mut Self로 바꾸려 하지 말고, Cell<u32>의 get/set으로 값을 다룬다.",
            "new는 Cell::new(start)와 PhantomPinned로 만든다. poll에서는 self.remaining.get()이 0이면 Ready(0), 아니면 self.remaining.set(remaining - 1); cx.waker().wake_by_ref(); Poll::Pending.",
            "1) new: Self { remaining: Cell::new(start), _pin: PhantomPinned } 2) poll: r=self.remaining.get(); r==0 ? Ready(0) : { set(r-1); wake_by_ref(); Pending }.",
        ],
        learned="PhantomPinned로 !Unpin Future를 만들고, unsafe 없이 Cell을 통해 Pin된 상태를 갱신하는 방법과 Box::pin으로 고정하는 방법을 익혔다.",
        why="Pin<&mut PinnedCountdown>은 Deref로 &PinnedCountdown을 제공하므로 Cell::get/set을 호출할 수 있다. PhantomPinned 때문에 컴파일러는 이 타입이 Unpin이 아니라고 판단해 Pin 뒤로 이동하는 코드를 막는다. Box::pin은 힙에 값을 고정해 주소가 변하지 않게 한다.",
        compiler="PhantomPinned 필드가 없으면 PinnedCountdown은 자동으로 Unpin이 되어 Pin 계약이 사라진다. Cell<u32>는 !Sync이므로 이 Future는 단일 스레드 실행에 적합하다. Pin<&mut Self>에서 &mut Self를 얻으려 하면 T: Unpin이 아니므로 컴파일 오류가 난다.",
        runtime="Pin 자체는 런타임 기능이 아니라 컴파일 타임 계약이다. 실제 실행에서는 executor가 Future를 Box::pin 등으로 고정한 뒤 poll한다. Pin된 주소가 유지되므로 self-referential 구조도 안전할 수 있다.",
        mistakes=["PhantomPinned를 빼서 !Unpin 성질을 잃는 경우", "Pin<&mut Self>를 억지로 &mut Self로 바꾸려 unsafe를 쓰는 경우", "Cell 대신 일반 u32 필드를 두고 self를 mut로 바꾸려다 컴파일 오류를 내는 경우"],
        real_world="async fn이 반환하는 Future는 컴파일러가 만든 self-referential 상태 기계이므로 대부분 !Unpin이다. 그래서 tokio::spawn은 내부적으로 Future를 Pin<Box<...>>하거나 태스크에 고정한다. async 블록을 Box::pin하는 패턴도 이 때문에 등장한다.",
    ),
    ex(
        id="094", slug="simple_executor", title="간단한 Executor", difficulty="Advanced", kind="Mini Project", time_minutes=18,
        objective="std::thread::park/unpark와 Wake 기반 Waker로 Future를 완료까지 구동하는 안전한 block_on executor를 구현한다.",
        theory="executor의 핵심 루프는 poll → Ready면 반환, Pending이면 잠들기 → Waker가 깨우면 다시 poll이다. std::task::Wake를 구현한 ThreadWaker는 현재 스레드 핸들과 AtomicBool을 들고, wake()에서 플래그를 true로 만들고 thread.unpark()를 호출한다. block_on은 Future를 Box::pin으로 고정하고 Context를 만들어 poll한다. Pending이면 '플래그를 false로 바꾸는 데 성공할 때까지' thread::park()로 잠든다. 이 순서가 중요하다: Pending 반환과 park 사이에 wake가 와도 플래그가 true이므로 잠들지 않고 즉시 다시 poll한다.",
        apis=["std::task::Wake", "Waker::from(Arc<W>)", "Context::from_waker", "thread::park", "thread::unpark", "Box::pin"],
        requirements=["block_on_simple<F: Future>(future: F) -> F::Output을 구현하시오.", "ThreadWaker가 wake 시 AtomicBool을 true로 만들고 thread.unpark()를 호출하게 하시오.", "poll이 Pending이면 플래그가 false인 동안 thread::park()로 대기하되, wake가 이미 왔으면 park하지 않으시오.", "Ready(value)이면 값을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "unsafe를 사용하지 마시오.", "바쁜 루프(busy loop)로 Pending을 폴링하지 마시오."],
        tests=["ready_future_returns_immediately", "parks_until_thread_waker_fires", "handles_multiple_wake_rounds"],
        stub="""
use std::future::Future;

pub fn block_on_simple<F: Future>(future: F) -> F::Output {
    todo!()
}
""",
        solution=r"""
use std::future::Future;
use std::pin::Pin;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};
use std::thread::{self, Thread};

struct ThreadWaker {
    thread: Thread,
    notified: AtomicBool,
}

impl ThreadWaker {
    fn notify(&self) {
        self.notified.store(true, Ordering::SeqCst);
        self.thread.unpark();
    }
}

impl Wake for ThreadWaker {
    fn wake(self: Arc<Self>) {
        self.notify();
    }

    fn wake_by_ref(self: &Arc<Self>) {
        self.notify();
    }
}

pub fn block_on_simple<F: Future>(future: F) -> F::Output {
    let state = Arc::new(ThreadWaker {
        thread: thread::current(),
        notified: AtomicBool::new(false),
    });
    let waker = Waker::from(Arc::clone(&state));
    let mut cx = Context::from_waker(&waker);
    let mut future = Box::pin(future);

    loop {
        match future.as_mut().poll(&mut cx) {
            Poll::Ready(value) => return value,
            Poll::Pending => {
                // If a wake arrived after poll returned Pending but before this check,
                // notified is already true and we skip parking. If it arrives after
                // the check but before park, unpark stores a token and park returns
                // immediately. No wake-up can be lost.
                while !state.notified.swap(false, Ordering::SeqCst) {
                    thread::park();
                }
            }
        }
    }
}
""",
        wrong=r"""
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll, Waker};

pub fn block_on_simple<F: Future>(future: F) -> F::Output {
    // Wrong: polls only once with a no-op waker and gives up on Pending.
    let mut cx = Context::from_waker(Waker::noop());
    let mut future = Box::pin(future);
    match future.as_mut().poll(&mut cx) {
        Poll::Ready(value) => value,
        Poll::Pending => panic!("future was pending; executor gave up"),
    }
}
""",
        test=r"""
use exercise::block_on_simple;
use std::future::Future;
use std::pin::Pin;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::task::{Context, Poll, Waker};
use std::thread;
use std::time::Duration;

struct ThreadWake {
    started: bool,
    done: Arc<AtomicBool>,
}

impl Future for ThreadWake {
    type Output = u32;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        if self.done.load(Ordering::SeqCst) {
            return Poll::Ready(99);
        }
        if !self.started {
            self.started = true;
            let done = Arc::clone(&self.done);
            let waker = cx.waker().clone();
            thread::spawn(move || {
                thread::sleep(Duration::from_millis(10));
                done.store(true, Ordering::SeqCst);
                waker.wake();
            });
        }
        Poll::Pending
    }
}

struct WakeTwice {
    stage: u8,
}

impl Future for WakeTwice {
    type Output = u32;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        if self.stage == 2 {
            return Poll::Ready(123);
        }
        self.stage += 1;
        let waker = cx.waker().clone();
        thread::spawn(move || {
            thread::sleep(Duration::from_millis(3));
            waker.wake();
        });
        Poll::Pending
    }
}

#[test]
fn ready_future_returns_immediately() {
    assert_eq!(block_on_simple(async { 1 + 2 }), 3);
    assert_eq!(block_on_simple(async { String::from("done") }), "done");
}

#[test]
fn parks_until_thread_waker_fires() {
    let future = ThreadWake {
        started: false,
        done: Arc::new(AtomicBool::new(false)),
    };
    assert_eq!(block_on_simple(future), 99);
}

#[test]
fn handles_multiple_wake_rounds() {
    assert_eq!(block_on_simple(WakeTwice { stage: 0 }), 123);
}
""",
        hints=[
            "Waker는 std::task::Wake를 구현한 타입의 Arc로 만들 수 있다. 그 타입이 현재 thread::Thread 핸들과 AtomicBool을 들고 wake 시 플래그를 세우고 unpark하게 하자.",
            "block_on 루프: future를 Box::pin하고 Context::from_waker로 poll한다. Ready면 반환, Pending이면 while !notified.swap(false, SeqCst) { thread::park(); }로 잠든다.",
            "1) ThreadWaker { thread: current(), notified: AtomicBool } + impl Wake 2) Arc로 Waker::from 3) loop { poll → Ready 반환 / Pending이면 notified.swap(false)가 false인 동안 park }.",
        ],
        learned="executor가 Future를 Box::pin하고 Context/Waker를 제공하며, Pending 시 park하고 Waker의 unpark로 깨어나 다시 poll하는 전체 루프를 safe Rust로 구현했다.",
        why="wake가 poll 직후에 와서 notified=true가 되면 swap(false)가 true를 반환해 park를 건너뛰고 바로 다시 poll한다. wake가 검사 후 park 전에 오면 unpark가 토큰을 저장해 park가 즉시 반환한다. wake가 park 중에 오면 park가 깨어난다. 따라서 wake-up이 유실되지 않는다.",
        compiler="Waker::from(Arc<ThreadWaker>)는 Wake + Send + Sync + 'static 구현을 사용한다. Box::pin(future)는 Future가 !Unpin이어도 고정된 Pin<Box<F>>를 만들어 as_mut().poll을 호출할 수 있게 한다. unsafe는 전혀 필요 없다.",
        runtime="OS 스레드는 thread::park에서 잠들고, 다른 스레드(또는 waker를 호출한 태스크)의 unpark로 깨어난다. 이 executor는 한 번에 하나의 Future만 구동하는 block_on이며, 여러 태스크를 스케줄하지는 않는다.",
        mistakes=["notified 검사 없이 무조건 park해 wake-up을 잃는 경우(Pending 반환과 park 사이의 race)", "Pending에서 busy loop를 돌아 CPU를 100% 쓰는 경우", "Waker::noop()을 사용해 깨어날 방법이 없는 Future를 만드는 경우", "이미 Tokio 런타임 스레드 안에서 이 block_on을 호출해 스레드를 막는 경우"],
        real_world="futures::executor::block_on과 tokio::runtime::Runtime::block_on의 축소판이다. park/unpark 기반 executor는 단순하지만, park 중인 스레드는 깨우는 쪽이 unpark를 호출해야 한다는 계약을 이해하는 것이 중요하다. Tokio는 여기에 다중 태스크 큐, work stealing, 타이머/I/O 드라이버를 더한다.",
    ),
    ex(
        id="095", slug="task_queue_wakeup", title="Task Queue 및 Wake-up 실험", difficulty="Challenge", kind="Mini Project", time_minutes=25,
        objective="Waker가 호출된 태스크만 실행 큐에 넣는 wake 기반 task queue executor를 구현하고, busy polling과 poll 횟수로 구분한다.",
        theory="여러 Future를 구동하는 executor는 각 태스크에 고유 id와 Waker를 부여한다. 공유 스케줄러는 실행 큐(VecDeque<usize>)와 태스크별 scheduled 플래그(AtomicBool)를 가진다. TaskWaker::wake는 해당 태스크의 scheduled가 false일 때만 true로 바꾸고 큐에 id를 넣는다(중복 예약 방지). executor는 큐에서 id를 꺼낼 때 scheduled를 false로 되돌리고 Future를 poll한다. Ready면 결과를 저장하고, Pending이면 Future만 다시 저장하며 큐에 넣지 않는다. 다시 poll되려면 그 태스크의 Waker가 호출되어야 한다. 이 방식은 Pending인 태스크를 무조건 다시 큐에 넣는 busy polling과 달리 실제로 깨어난 태스크만 poll한다.",
        apis=["VecDeque<usize>", "Mutex<VecDeque<usize>>", "AtomicBool per task", "impl Wake", "Waker::from(Arc<TaskWaker>)", "Pin<Box<dyn Future<Output = u32>>>"],
        requirements=["run_tasks(futures)는 입력 순서대로 결과 Vec<u32>를 반환하시오.", "각 태스크 id마다 TaskWaker를 만들고, wake 시 scheduled가 false일 때만 큐에 id를 push하시오.", "executor는 큐에서 id를 꺼낼 때 scheduled[id]를 false로 만들고 Future를 poll하시오.", "Ready면 results[id]에 저장하고, Pending이면 Future를 다시 저장하되 직접 큐에 넣지 마시오.", "큐가 비면 종료하고 모든 태스크의 결과를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "unsafe를 사용하지 마시오.", "Pending일 때 무조건 재큐잉하지 마시오."],
        manual_review=["Pending 처리에서 큐에 직접 push하지 않고 Waker 호출에만 재스케줄을 맡기는지 확인한다. poll 횟수 테스트가 busy polling을 검출한다."],
        tests=["runs_ready_tasks_in_order", "wakes_reschedule_yielding_tasks", "does_not_repoll_without_wake"],
        stub="""
use std::future::Future;
use std::pin::Pin;

pub fn run_tasks(futures: Vec<Pin<Box<dyn Future<Output = u32>>>>) -> Vec<u32> {
    let _ = futures;
    todo!()
}
""",
        solution=r"""
use std::collections::VecDeque;
use std::future::Future;
use std::pin::Pin;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Wake, Waker};

struct Scheduler {
    queue: Mutex<VecDeque<usize>>,
    scheduled: Vec<AtomicBool>,
}

struct TaskWaker {
    id: usize,
    scheduler: Arc<Scheduler>,
}

impl TaskWaker {
    fn schedule(&self) {
        // Only enqueue once per wake-up. Spell out the shared `scheduled` flag.
        if !self.scheduler.scheduled[self.id].swap(true, Ordering::SeqCst) {
            self.scheduler
                .queue
                .lock()
                .expect("scheduler queue poisoned")
                .push_back(self.id);
        }
    }
}

impl Wake for TaskWaker {
    fn wake(self: Arc<Self>) {
        self.schedule();
    }

    fn wake_by_ref(self: &Arc<Self>) {
        self.schedule();
    }
}

pub fn run_tasks(futures: Vec<Pin<Box<dyn Future<Output = u32>>>>) -> Vec<u32> {
    let task_count = futures.len();
    let scheduler = Arc::new(Scheduler {
        queue: Mutex::new((0..task_count).collect()),
        scheduled: (0..task_count).map(|_| AtomicBool::new(true)).collect(),
    });
    let wakers: Vec<Waker> = (0..task_count)
        .map(|id| {
            Waker::from(Arc::new(TaskWaker {
                id,
                scheduler: Arc::clone(&scheduler),
            }))
        })
        .collect();

    let mut tasks: Vec<Option<Pin<Box<dyn Future<Output = u32>>>>> =
        futures.into_iter().map(Some).collect();
    let mut results: Vec<Option<u32>> = (0..task_count).map(|_| None).collect();

    loop {
        let next_id = scheduler
            .queue
            .lock()
            .expect("scheduler queue poisoned")
            .pop_front();
        let Some(id) = next_id else {
            break;
        };

        // Mark the task as not scheduled before polling, so a wake during poll
        // (or from another task) enqueues it again.
        scheduler.scheduled[id].store(false, Ordering::SeqCst);
        let mut future = tasks[id]
            .take()
            .expect("completed task was scheduled again");
        let mut cx = Context::from_waker(&wakers[id]);
        match future.as_mut().poll(&mut cx) {
            Poll::Ready(value) => {
                results[id] = Some(value);
                // `future` is dropped here; this task is never polled again.
            }
            Poll::Pending => {
                // Do NOT push the task back here. It is re-enqueued only when its
                // own waker is called later.
                tasks[id] = Some(future);
            }
        }
    }

    results
        .into_iter()
        .map(|result| result.expect("task did not complete: was its waker never called?"))
        .collect()
}
""",
        wrong=r"""
use std::collections::VecDeque;
use std::future::Future;
use std::pin::Pin;
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};

struct NoopWaker;

impl Wake for NoopWaker {
    fn wake(self: Arc<Self>) {}
    fn wake_by_ref(self: &Arc<Self>) {}
}

pub fn run_tasks(futures: Vec<Pin<Box<dyn Future<Output = u32>>>>) -> Vec<u32> {
    // Wrong: ignores wakers and busy-requeues every Pending task. It produces the
    // right results but polls tasks that are not ready far too often.
    let waker = Waker::from(Arc::new(NoopWaker));
    let mut cx = Context::from_waker(&waker);
    let task_count = futures.len();
    let mut tasks: Vec<Option<Pin<Box<dyn Future<Output = u32>>>>> =
        futures.into_iter().map(Some).collect();
    let mut results: Vec<Option<u32>> = (0..task_count).map(|_| None).collect();
    let mut queue: VecDeque<usize> = (0..task_count).collect();

    while let Some(id) = queue.pop_front() {
        let mut future = tasks[id].take().expect("task slot empty");
        match future.as_mut().poll(&mut cx) {
            Poll::Ready(value) => {
                results[id] = Some(value);
            }
            Poll::Pending => {
                tasks[id] = Some(future);
                queue.push_back(id); // busy polling
            }
        }
    }

    results.into_iter().map(|result| result.unwrap()).collect()
}
""",
        test=r"""
use exercise::run_tasks;
use std::future::Future;
use std::pin::Pin;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Waker};

fn boxed<F: Future<Output = u32> + 'static>(future: F) -> Pin<Box<dyn Future<Output = u32>>> {
    Box::pin(future)
}

struct YieldCount {
    yields_left: usize,
    value: u32,
    polls: usize,
}

impl Future for YieldCount {
    type Output = u32;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        self.polls += 1;
        if self.yields_left == 0 {
            Poll::Ready(self.value)
        } else {
            self.yields_left -= 1;
            cx.waker().wake_by_ref();
            Poll::Pending
        }
    }
}

#[test]
fn runs_ready_tasks_in_order() {
    let futures = vec![
        boxed(YieldCount { yields_left: 0, value: 10, polls: 0 }),
        boxed(YieldCount { yields_left: 0, value: 20, polls: 0 }),
        boxed(YieldCount { yields_left: 0, value: 30, polls: 0 }),
    ];
    assert_eq!(run_tasks(futures), vec![10, 20, 30]);
}

#[test]
fn wakes_reschedule_yielding_tasks() {
    let futures = vec![
        boxed(YieldCount { yields_left: 2, value: 7, polls: 0 }),
        boxed(YieldCount { yields_left: 1, value: 8, polls: 0 }),
        boxed(YieldCount { yields_left: 0, value: 9, polls: 0 }),
    ];
    assert_eq!(run_tasks(futures), vec![7, 8, 9]);
}

struct Controller {
    released: bool,
    f_waker: Option<Waker>,
}

struct WaiterFuture {
    shared: Arc<Mutex<Controller>>,
    polls: Arc<AtomicUsize>,
}

impl Future for WaiterFuture {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        self.polls.fetch_add(1, Ordering::SeqCst);
        let mut shared = self.shared.lock().unwrap();
        if shared.released {
            Poll::Ready(100)
        } else {
            shared.f_waker = Some(cx.waker().clone());
            Poll::Pending
        }
    }
}

struct ReleaserFuture {
    shared: Arc<Mutex<Controller>>,
    polls: Arc<AtomicUsize>,
    self_wakes_left: usize,
}

impl Future for ReleaserFuture {
    type Output = u32;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        self.polls.fetch_add(1, Ordering::SeqCst);
        if self.self_wakes_left == 0 {
            return Poll::Ready(200);
        }
        self.self_wakes_left -= 1;
        if self.self_wakes_left == 0 {
            // Release the waiter and wake it through its stored waker.
            let waker = {
                let mut shared = self.shared.lock().unwrap();
                shared.released = true;
                shared.f_waker.take()
            };
            if let Some(waker) = waker {
                waker.wake();
            }
        }
        cx.waker().wake_by_ref();
        Poll::Pending
    }
}

#[test]
fn does_not_repoll_without_wake() {
    let shared = Arc::new(Mutex::new(Controller {
        released: false,
        f_waker: None,
    }));
    let f_polls = Arc::new(AtomicUsize::new(0));
    let g_polls = Arc::new(AtomicUsize::new(0));
    let f = boxed(WaiterFuture {
        shared: Arc::clone(&shared),
        polls: Arc::clone(&f_polls),
    });
    let g = boxed(ReleaserFuture {
        shared: Arc::clone(&shared),
        polls: Arc::clone(&g_polls),
        self_wakes_left: 2,
    });
    let results = run_tasks(vec![f, g]);
    assert_eq!(results, vec![100, 200]);
    assert_eq!(
        f_polls.load(Ordering::SeqCst),
        2,
        "a Pending task must be polled again only after its waker is called"
    );
    assert_eq!(g_polls.load(Ordering::SeqCst), 3);
}
""",
        hints=[
            "스케줄러는 실행 큐 VecDeque<usize>와 태스크별 scheduled: Vec<AtomicBool>을 가진다. TaskWaker는 id와 Arc<Scheduler>를 들고, wake 시 scheduled가 false일 때만 true로 바꾸고 큐에 push한다.",
            "executor는 큐에서 id를 꺼낼 때 scheduled[id]=false로 만들고, tasks[id].take()로 Future를 꺼내 poll한다. Ready면 results[id]에 저장하고, Pending이면 Future를 다시 tasks[id]에 넣기만 하고 큐에는 넣지 않는다.",
            "1) Scheduler { queue: 초기 0..n, scheduled: [true; n] } 2) 각 id마다 TaskWaker Arc로 Waker 생성 3) loop: pop id → scheduled=false → take future → poll 4) Ready: results[id]=Some(v) / Pending: tasks[id]=Some(future) 5) 큐가 비면 results 반환.",
        ],
        learned="wake 기반 task queue executor가 Waker와 scheduled 플래그로 깨어난 태스크만 정확히 한 번 재스케줄하며, Pending을 무조건 재큐잉하는 busy polling과 근본적으로 다르다는 것을 poll 횟수로 확인했다.",
        why="WaiterFuture F는 첫 poll에서 Pending이 되고 아무도 자기 waker를 호출하지 않으므로 큐에 다시 들어가지 않는다. ReleaserFuture G만 스스로를 두 번 깨워 진행하다가, 두 번째 poll에서 released=true로 만들고 F의 저장된 Waker를 호출한다. 그제서야 F가 큐에 들어가 두 번째 poll에서 Ready(100)가 된다. 그래서 F의 poll 횟수는 정확히 2다. busy polling executor는 F를 매 순회 다시 poll해 횟수가 2를 초과한다.",
        compiler="scheduled: Vec<AtomicBool>과 Mutex<VecDeque<usize>>를 가진 Scheduler는 Sync이므로 Arc로 공유할 수 있다. Waker::from(Arc<TaskWaker>)는 TaskWaker: Wake + Send + Sync일 때 사용 가능하다. Future를 tasks[id].take()로 잠시 꺼내 poll하므로 poll 중 자기 자신을 다시 빌리는 문제를 피한다.",
        runtime="wake_by_ref는 현재 poll 중인 태스크를 큐 뒤에 다시 넣는다. scheduled 플래그 덕분에 같은 wake가 여러 번 와도 큐에는 한 번만 들어간다. 실행 큐가 비면 더 이상 poll할 태스크가 없다는 뜻이며, 이는 모든 태스크가 완료되었거나 누군가 wake를 잊었다는 의미다.",
        mistakes=["Pending일 때 큐에 직접 push해 busy polling을 하는 경우", "wake 시 scheduled 플래그를 확인하지 않아 완료된 태스크가 중복 poll되어 panic하는 경우", "큐에서 꺼낼 때 scheduled를 false로 되돌리지 않아 poll 중 발생한 self-wake가 무시되는 경우", "Waker::from에 매번 새 TaskWaker를 만들어 동일성/중복 예약 문제를 일으키는 경우"],
        real_world="Tokio의 멀티스레드 스케줄러도 각 태스크에 Waker를 두고, 깨어난 태스크를 로컬/글로벌 실행 큐에 넣는 같은 원리로 동작한다. 여기에 work stealing, LIFO slot, cooperative budget, 타이머/I/O 드라이버가 추가될 뿐이다. 이 문제를 이해하면 '왜 await 없이 도는 루프가 다른 태스크를 굶기는가', '왜 Pending인데 wake가 없으면 멈추는가'를 근본적으로 설명할 수 있다.",
    ),
]
