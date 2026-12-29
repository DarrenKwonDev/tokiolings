from ._base import ex

CHAPTER = {
    "code": "00",
    "title": "Rust Concurrency Foundations",
    "dir": "00_concurrency_foundations",
    "summary": "OS Thread, 소유권 이전, Arc/Mutex, Send/Sync로 Tokio 이전의 기준점 만들기",
    "intro": """
Tokio를 배우기 전에 OS Thread 기반 동시성을 손으로 직접 다룬다. 이 챕터의 목적은 암기가 아니라 **비교 기준점**을 만드는 것이다. 스레드를 만들고 join하는 일, 데이터를 소유권째 옮기는 일, 공유 상태를 Arc와 Mutex로 감싸는 일을 직접 해 보면 이후에 Tokio의 태스크(Task)와 런타임(Runtime)이 무엇을 대신해 주고 무엇을 대신해 주지 않는지 선명해진다.

Mara Bos의 *Rust Atomics and Locks* 1장 수준을 참고하되, Atomic memory ordering 같은 심화 주제는 다루지 않는다. 여기서는 `std::thread`, `Arc`, `Mutex`, `Send`, `Sync`만 사용한다.
""",
    "goals": [
        "std::thread::spawn과 JoinHandle로 OS Thread를 생성하고 결과를 수집한다.",
        "move closure로 데이터 소유권을 스레드 안으로 옮기는 이유를 이해한다.",
        "thread::scope가 왜 non-'static borrow를 허용하는지 설명한다.",
        "Arc와 Mutex로 공유 소유권과 상호 배제를 구현한다.",
        "Send/Sync가 타입 수준에서 무엇을 보장하는지 구분한다.",
    ],
    "notes": "이 챕터의 모든 함수는 동기(synchronous) 코드다. Tokio 런타임은 등장하지 않는다. 스레드 ID를 반환하는 문제는 실제로 다른 OS Thread에서 실행됐는지 확인하기 위한 장치다.",
    "docs": [
        ("std::thread", "https://doc.rust-lang.org/std/thread/index.html"),
        ("Rust Atomics and Locks - Chapter 1: Basics", "https://marabos.nl/atomics/basics.html"),
    ],
}

EXERCISES = [
    ex(
        id="001", slug="thread_spawn", title="std::thread::spawn", difficulty="Beginner", kind="Implementation", time_minutes=4,
        objective="std::thread::spawn으로 새 OS Thread를 만들고, 그 스레드에서 계산한 값을 반환받는다.",
        theory="std::thread::spawn은 클로저를 새 OS Thread에서 실행하고 JoinHandle을 반환한다. 호출한 스레드는 기다리지 않고 바로 다음 줄로 진행한다. 새 스레드에서 실행되는지 확인하려면 ThreadId를 비교한다. spawn에는 'static 클로저가 필요하다는 점도 기억하자.",
        apis=["std::thread::spawn", "std::thread::current().id()", "JoinHandle::join"],
        requirements=["새 스레드에서 42를 계산해 반환하시오.", "그 스레드의 ThreadId와 계산 결과를 함께 반환하시오."],
        constraints=["호출한 스레드에서 직접 값을 만들어 반환하지 마시오."],
        manual_review=["계산 클로저가 실제로 thread::spawn 안에서 실행되는지 확인한다. ThreadId 테스트가 우회를 어느 정도 막지만 구현 의도를 직접 확인한다."],
        tests=["returns_expected_value", "runs_on_another_thread", "repeatable"],
        stub="""
use std::thread::{self, ThreadId};

pub fn compute_on_thread() -> (u64, ThreadId) {
    todo!()
}
""",
        solution=r"""
use std::thread::{self, ThreadId};

pub fn compute_on_thread() -> (u64, ThreadId) {
    let handle = thread::spawn(|| (42, thread::current().id()));
    handle.join().expect("worker thread panicked")
}
""",
        wrong=r"""
use std::thread::{self, ThreadId};

pub fn compute_on_thread() -> (u64, ThreadId) {
    // Wrong: computes on the caller thread and never spawns anything.
    (42, thread::current().id())
}
""",
        test=r"""
use exercise::compute_on_thread;
use std::thread;

#[test]
fn returns_expected_value() {
    assert_eq!(compute_on_thread().0, 42);
}

#[test]
fn runs_on_another_thread() {
    let caller = thread::current().id();
    let (value, worker) = compute_on_thread();
    assert_eq!(value, 42);
    assert_ne!(worker, caller, "the value must be computed on a spawned thread");
}

#[test]
fn repeatable() {
    let caller = thread::current().id();
    for _ in 0..5 {
        let (value, worker) = compute_on_thread();
        assert_eq!(value, 42);
        assert_ne!(worker, caller);
    }
}
""",
        hints=[
            "새 스레드를 만들려면 클로저를 받는 함수가 필요하다. 호출한 스레드는 join하기 전까지 기다리지 않는다.",
            "std::thread::spawn(|| ...)는 JoinHandle을 돌려준다. 값은 JoinHandle::join()의 Result에서 꺼낸다. 스레드 안에서는 std::thread::current().id()를 쓸 수 있다.",
            "1) handle = thread::spawn(|| (42, thread::current().id())) 2) handle.join() 3) 성공 값을 반환한다.",
        ],
        learned="OS Thread를 만들고 join해 반환값을 받는 가장 기본적인 형태를 익혔다.",
        why="thread::spawn은 새 실행 흐름을 만들고, join은 그 실행이 끝날 때까지 호출자를 블로킹하며 Result<T, Box<dyn Any + Send>>를 돌려준다. ThreadId는 실행된 OS Thread를 식별하므로 호출자와 다르면 실제로 다른 스레드에서 실행된 것이다.",
        compiler="클로저가 'static이어야 하고 캡처한 값이 Send여야 spawn이 컴파일된다. 다른 스레드로 값이 안전하게 이동할 수 있음을 타입 시스템이 검사한다.",
        runtime="OS가 새 스레드를 만들고 스케줄한다. join은 OS 수준의 동기화를 통해 완료를 기다린다. Tokio 런타임은 관여하지 않는다.",
        mistakes=["spawn만 하고 join을 잊으면 결과를 얻을 수 없고, JoinHandle을 drop하면 스레드는 분리(detach)된다.", "작업이 너무 짧으면 OS 스레드 생성 비용이 계산 비용보다 커진다.", "클로저가 참조를 캡처하면 'static 요구사항 때문에 컴파일되지 않는다."],
        real_world="CPU를 많이 쓰는 독립 작업, 테스트에서 블로킹 호출을 격리할 때 사용한다. Tokio 코드에서는 보통 tokio::spawn을 쓰지만, 그 내부도 OS 스레드 풀 위에서 동작한다는 점을 기억하자.",
    ),
    ex(
        id="002", slug="join_handle_return_value", title="JoinHandle과 반환값", difficulty="Beginner", kind="Implementation", time_minutes=5,
        objective="JoinHandle::join으로 워커 스레드의 반환값을 수집하고, 클로저가 동적으로 전달되는 것을 관찰한다.",
        theory="thread::spawn은 JoinHandle<T>를 반환한다. T는 클로저의 반환 타입이다. join()을 호출하면 스레드가 끝날 때까지 기다렸다가 Result<T, Box<dyn Any + Send>>를 준다. 스레드가 panic하면 Err가 된다. 클로저를 인자로 받는 함수는 FnOnce() -> i32 + Send + 'static 제약을 사용한다.",
        apis=["std::thread::JoinHandle<T>", "JoinHandle::join", "FnOnce() -> T + Send + 'static"],
        requirements=["전달받은 클로저 f를 새 스레드에서 실행하시오.", "f의 반환값과 그 스레드의 ThreadId를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "호출한 스레드에서 f를 실행하지 마시오."],
        manual_review=["클로저 f가 thread::spawn으로 이동되어 실행되는지 확인한다."],
        tests=["returns_closure_result", "executes_on_worker_thread", "different_closures"],
        stub="""
use std::thread::{self, ThreadId};

pub fn run_and_collect<F>(f: F) -> (i32, ThreadId)
where
    F: FnOnce() -> i32 + Send + 'static,
{
    todo!()
}
""",
        solution=r"""
use std::thread::{self, ThreadId};

pub fn run_and_collect<F>(f: F) -> (i32, ThreadId)
where
    F: FnOnce() -> i32 + Send + 'static,
{
    let handle = thread::spawn(move || (f(), thread::current().id()));
    handle.join().expect("worker thread panicked")
}
""",
        wrong=r"""
use std::thread::{self, ThreadId};

pub fn run_and_collect<F>(f: F) -> (i32, ThreadId)
where
    F: FnOnce() -> i32 + Send + 'static,
{
    // Wrong: invokes the closure on the caller thread.
    (f(), thread::current().id())
}
""",
        test=r"""
use exercise::run_and_collect;
use std::thread;

#[test]
fn returns_closure_result() {
    assert_eq!(run_and_collect(|| 6 * 7).0, 42);
}

#[test]
fn executes_on_worker_thread() {
    let caller = thread::current().id();
    let (value, worker) = run_and_collect(|| -15);
    assert_eq!(value, -15);
    assert_ne!(worker, caller);
}

#[test]
fn different_closures() {
    let input = 1_000i32;
    let (a, _) = run_and_collect(move || input + 1);
    let (b, _) = run_and_collect(|| 0);
    assert_eq!((a, b), (1_001, 0));
}
""",
        hints=[
            "f는 한 번만 호출할 수 있는 클로저이고, 소유권째 새 스레드로 보내야 한다.",
            "thread::spawn(move || ...)로 f를 옮기고, 클로저 안에서 f()를 호출한다. 반환값은 handle.join()에서 꺼낸다.",
            "1) handle = thread::spawn(move || (f(), thread::current().id())) 2) handle.join().expect(...) 3) 그 튜플을 반환한다.",
        ],
        learned="클로저를 스레드로 이동시켜 실행하고, JoinHandle<T>의 T가 클로저의 반환 타입이 된다는 것을 확인했다.",
        why="move 키워드가 f의 소유권을 새 스레드 클로저로 옮긴다. 새 스레드는 f()를 호출한 뒤 결과와 자신의 ThreadId를 반환하고, join이 그 튜플을 호출자에게 전달한다.",
        compiler="F: FnOnce() -> i32 + Send + 'static이므로 f를 정확히 한 번 호출할 수 있고, 다른 스레드로 안전하게 이동할 수 있으며, 참조가 아닌 소유 데이터만 캡처했음이 보장된다.",
        runtime="OS 스레드가 f를 실행한다. join은 반환값이 준비될 때까지 호출 스레드를 블로킹한다.",
        mistakes=["join()의 Result를 unwrap하지 않고 T로 착각하는 경우", "move를 빼서 f를 빌리려다 'static 오류가 나는 경우", "FnMut나 Fn을 요구해 불필요하게 제약을 넓히는 경우"],
        real_world="작업 클로저를 워커에 위임하는 간단한 스레드 풀이나 테스트 하네스에서 자주 쓰는 패턴이다. Tokio의 tokio::spawn도 클로저를 받아 JoinHandle<T>를 돌려준다는 점에서 모양이 닮았다.",
    ),
    ex(
        id="003", slug="move_closure_ownership", title="move closure와 소유권 이전", difficulty="Beginner", kind="Compile Fix", time_minutes=6,
        objective="참조를 캡처한 클로저가 'static 요구사항을 만족하지 못하는 이유를 이해하고 move로 소유권을 이전한다.",
        theory="thread::spawn에 넘기는 클로저는 'static이어야 한다. 새 스레드는 호출 스레드보다 오래 살 수 있으므로 호출 스택의 지역 변수를 빌릴 수 없다. move 클로저는 캡처한 값의 소유권을 가져가므로 'static이 된다. 대신 호출자는 그 값을 더 이상 사용할 수 없다.",
        apis=["move closure", "thread::spawn", "'static bound"],
        requirements=["주어진 함수가 컴파일되도록 수정하시오.", "원본 String을 복제하지 말고 소유권째 새 스레드로 옮기시오.", "새 스레드에서 원본 문자열과 그 스레드의 ThreadId를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "문자열을 clone하거나 호출 스레드에서 값을 반환하지 마시오."],
        manual_review=["String을 clone하지 않고 move로 이동했는지 확인한다. 동작만으로는 clone과 원본 이동을 구분하기 어렵다."],
        tests=["returns_original_text", "runs_on_worker_thread", "handles_unicode"],
        stub="""
use std::thread::{self, ThreadId};

pub fn move_string_into_thread(text: String) -> (String, ThreadId) {
    let borrowed = &text;
    let handle = thread::spawn(|| (borrowed.clone(), thread::current().id()));
    handle.join().expect("worker thread panicked")
}
""",
        solution=r"""
use std::thread::{self, ThreadId};

pub fn move_string_into_thread(text: String) -> (String, ThreadId) {
    let handle = thread::spawn(move || (text, thread::current().id()));
    handle.join().expect("worker thread panicked")
}
""",
        wrong=r"""
use std::thread::{self, ThreadId};

pub fn move_string_into_thread(text: String) -> (String, ThreadId) {
    // Wrong: computes on the caller thread. It compiles, but does not transfer
    // ownership to a worker thread.
    (text, thread::current().id())
}
""",
        test=r"""
use exercise::move_string_into_thread;
use std::thread;

#[test]
fn returns_original_text() {
    let input = String::from("order-123");
    let (text, _) = move_string_into_thread(input);
    assert_eq!(text, "order-123");
}

#[test]
fn runs_on_worker_thread() {
    let caller = thread::current().id();
    let (text, worker) = move_string_into_thread("BTC-USD".to_string());
    assert_eq!(text, "BTC-USD");
    assert_ne!(worker, caller);
}

#[test]
fn handles_unicode() {
    let (text, worker) = move_string_into_thread("주문-체결-42".to_string());
    assert_eq!(text, "주문-체결-42");
    assert_ne!(worker, thread::current().id());
}
""",
        hints=[
            "컴파일러는 클로저가 text를 빌려서 새 스레드로 가져가려 한다고 알려준다. 새 스레드는 호출 스택보다 오래 살 수 있다.",
            "클로저가 캡처한 값을 소유하게 만들려면 클로저 앞에 move를 붙인다. thread::spawn(move || ...) 형태다.",
            "1) let handle = thread::spawn(move || (text, thread::current().id())); 2) handle.join() 3) 성공 값을 반환한다. text는 이제 호출자에서 사용할 수 없다.",
        ],
        learned="move 클로저가 캡처 변수의 소유권을 가져가 'static 요구사항을 만족시키는 방법을 익혔다.",
        why="text의 소유권이 클로저로 이동하면 클로저는 호출 스택의 수명에 묶이지 않는다. 따라서 새 스레드가 호출 스레드보다 오래 살아도 안전하다.",
        compiler="move가 없으면 E0373(closure may outlive current function)이 발생한다. move가 있으면 String: Send 덕분에 스레드 간 이동이 허용되고, 원래 변수는 이동 후 사용 불가가 된다.",
        runtime="문자열의 힙 버퍼 소유권이 새 스레드로 넘어가고, 스레드가 끝나면서 그 버퍼를 해제한다.",
        mistakes=["move를 붙인 뒤 원래 변수를 다시 쓰려 해서 borrow of moved value 오류가 나는 경우", "move를 붙였는데도 &text를 캡처해 참조를 옮기는 경우", "clone으로 해결해 불필요한 복사를 만드는 경우"],
        real_world="요청 본문, 주문 객체, 설정 문자열처럼 소유권이 명확한 데이터를 백그라운드 작업으로 넘길 때 기본이 되는 패턴이다. tokio::spawn에서도 똑같이 async move가 필요하다.",
    ),
    ex(
        id="004", slug="scoped_threads", title="Scoped Threads", difficulty="Beginner", kind="Implementation", time_minutes=6,
        objective="thread::scope로 지역 데이터를 빌리는 스레드를 만들고, 두 조각의 합을 구한다.",
        theory="thread::scope는 스코프가 끝나기 전에 내부 스레드가 모두 종료되도록 보장한다. 덕분에 스레드가 스코프 밖의 지역 변수를 빌릴 수 있고 'static이 필요 없다. 이 문제에서는 슬라이스를 앞/뒤 절반으로 나눠 두 스코프 스레드에서 합을 계산한다.",
        apis=["std::thread::scope", "Scope::spawn", "ScopedJoinHandle::join"],
        requirements=["thread::scope를 사용해 values 슬라이스를 두 부분으로 나누어 병렬로 합을 구하시오.", "두 부분합을 더해 반환하시오.", "빈 슬라이스는 0을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "입력 슬라이스를 복제하거나 소유권을 가져가지 마시오."],
        manual_review=["thread::scope와 두 개의 스코프 스레드를 실제로 사용했는지 확인한다. 단순히 values.iter().sum()으로도 테스트는 통과한다."],
        tests=["empty_slice", "single_element", "even_and_odd_lengths", "negative_values", "borrowed_input_stays_usable"],
        stub="""
pub fn scoped_sum(values: &[i64]) -> i64 {
    todo!()
}
""",
        solution=r"""
use std::thread;

pub fn scoped_sum(values: &[i64]) -> i64 {
    if values.is_empty() {
        return 0;
    }
    let mid = values.len() / 2;
    thread::scope(|scope| {
        let left = scope.spawn(|| values[..mid].iter().sum::<i64>());
        let right = scope.spawn(|| values[mid..].iter().sum::<i64>());
        left.join().expect("left worker panicked") + right.join().expect("right worker panicked")
    })
}
""",
        wrong=r"""
use std::thread;

pub fn scoped_sum(values: &[i64]) -> i64 {
    if values.is_empty() {
        return 0;
    }
    let mid = values.len() / 2;
    thread::scope(|scope| {
        // Wrong: the element at `mid` is skipped.
        let left = scope.spawn(|| values[..mid].iter().sum::<i64>());
        let right = scope.spawn(|| values[mid + 1..].iter().sum::<i64>());
        left.join().unwrap() + right.join().unwrap()
    })
}
""",
        test=r"""
use exercise::scoped_sum;

#[test]
fn empty_slice() {
    assert_eq!(scoped_sum(&[]), 0);
}

#[test]
fn single_element() {
    assert_eq!(scoped_sum(&[42]), 42);
}

#[test]
fn even_and_odd_lengths() {
    assert_eq!(scoped_sum(&[1, 2, 3, 4]), 10);
    assert_eq!(scoped_sum(&[1, 2, 3, 4, 5]), 15);
    assert_eq!(scoped_sum(&(1..=100).collect::<Vec<i64>>()), 5050);
}

#[test]
fn negative_values() {
    assert_eq!(scoped_sum(&[-5, 3, -2, 10, -1]), 5);
    assert_eq!(scoped_sum(&[-1, -2, -3]), -6);
}

#[test]
fn borrowed_input_stays_usable() {
    let data = vec![7i64, 11, 13, 17, 19];
    assert_eq!(scoped_sum(&data), 67);
    assert_eq!(data, vec![7, 11, 13, 17, 19]);
}
""",
        hints=[
            "스레드가 &[i64]를 빌릴 수 있도록 스코프 기반 스레드 기능이 필요하다. 일반 thread::spawn은 'static을 요구한다.",
            "std::thread::scope(|scope| { ... }) 안에서 scope.spawn(|| ...)을 호출하면 지역 슬라이스를 빌릴 수 있다. 각 JoinHandle은 join()으로 결과를 꺼낸다.",
            "1) 비었으면 0 반환 2) mid = len/2 3) scope 안에서 [..mid]와 [mid..] 합을 각각 spawn 4) 두 join 결과를 더한다.",
        ],
        learned="thread::scope가 스코프 내 모든 스레드의 종료를 보장하기 때문에 non-'static 빌림이 가능하다는 것을 확인했다.",
        why="scope는 클로저가 반환되기 전에 spawn된 스레드를 모두 join한다. 따라서 빌린 슬라이스가 스레드보다 먼저 사라지는 일이 없고, 컴파일러가 이를 허용한다.",
        compiler="값을 복제하지 않고 &[i64]를 스코프 스레드로 빌려줄 수 있다. 스코프 밖으로 JoinHandle이나 참조가 새어 나가지 못하도록 수명이 제한된다.",
        runtime="각 스코프 스레드는 별도 OS 스레드에서 합을 계산한다. 스코프 종료 시 자동 join이 일어나며 panic한 스레드가 있으면 scope가 panic한다.",
        mistakes=["mid를 잘못 계산해 원소를 빠뜨리거나 중복하는 경우", "스코프 밖에서 join 결과를 사용하려는 경우", "작은 입력에서도 무조건 스레드를 만들어 오버헤드가 커지는 경우"],
        real_world="큰 배열/슬라이스를 복사하지 않고 청크 단위로 병렬 처리할 때 유용하다. Rayon의 par_iter는 이 아이디어를 작업 훔치기(work stealing)까지 확장한 라이브러리다.",
    ),
    ex(
        id="005", slug="arc_shared_ownership", title="Arc와 공유 소유권", difficulty="Beginner", kind="Implementation", time_minutes=6,
        objective="Arc::clone으로 여러 스레드가 같은 데이터를 공유하고, strong count로 소유자 수를 관찰한다.",
        theory="Arc<T>는 원자적 참조 카운팅(atomic reference counting)으로 여러 스레드가 같은 값을 공유하게 한다. Arc::clone은 데이터를 복사하지 않고 소유자 수만 늘린다. Arc::strong_count는 현재 살아 있는 Arc 소유자 수를 알려준다. 여기서는 Barrier로 모든 워커가 Arc를 들고 있는 시점을 맞춘 뒤 개수를 읽는다.",
        apis=["std::sync::Arc", "Arc::clone", "Arc::strong_count", "std::sync::Barrier"],
        requirements=["데이터를 Arc로 감싸고 thread_count개의 스레드에 Arc::clone을 넘기시오.", "각 스레드는 공유 데이터의 길이를 반환하시오.", "모든 워커가 Arc를 보유한 시점의 strong_count와 각 스레드의 반환값을 함께 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "데이터 Vec<String>을 스레드마다 복제하지 마시오."],
        manual_review=["Arc::clone으로 공유했는지 확인한다. strong_count 테스트가 Vec 복제를 걸러낸다."],
        tests=["shares_ownership_across_threads", "zero_threads", "empty_data"],
        stub="""
use std::sync::Arc;

pub fn spawn_readers(data: Vec<String>, thread_count: usize) -> (Vec<usize>, usize) {
    todo!()
}
""",
        solution=r"""
use std::sync::{Arc, Barrier};
use std::thread;

pub fn spawn_readers(data: Vec<String>, thread_count: usize) -> (Vec<usize>, usize) {
    let shared = Arc::new(data);
    let barrier = Arc::new(Barrier::new(thread_count + 1));
    let handles: Vec<_> = (0..thread_count)
        .map(|_| {
            let data = Arc::clone(&shared);
            let barrier = Arc::clone(&barrier);
            thread::spawn(move || {
                barrier.wait();
                data.len()
            })
        })
        .collect();

    let owners = Arc::strong_count(&shared);
    barrier.wait();
    let results = handles
        .into_iter()
        .map(|handle| handle.join().expect("reader thread panicked"))
        .collect();
    (results, owners)
}
""",
        wrong=r"""
use std::sync::Arc;
use std::thread;

pub fn spawn_readers(data: Vec<String>, thread_count: usize) -> (Vec<usize>, usize) {
    // Wrong: each thread receives its own deep-cloned Vec, so nothing is shared.
    let mut handles = Vec::new();
    for _ in 0..thread_count {
        let copy = data.clone();
        handles.push(thread::spawn(move || copy.len()));
    }
    let results = handles.into_iter().map(|h| h.join().unwrap()).collect();
    (results, 1)
}
""",
        test=r"""
use exercise::spawn_readers;

#[test]
fn shares_ownership_across_threads() {
    let data = vec!["a".to_string(), "bb".to_string(), "ccc".to_string()];
    let (lengths, owners) = spawn_readers(data, 4);
    assert_eq!(lengths, vec![3, 3, 3, 3]);
    assert_eq!(owners, 5, "4 workers + the original Arc owner");
}

#[test]
fn zero_threads() {
    let (lengths, owners) = spawn_readers(vec!["only".to_string()], 0);
    assert!(lengths.is_empty());
    assert_eq!(owners, 1);
}

#[test]
fn empty_data() {
    let (lengths, owners) = spawn_readers(Vec::new(), 3);
    assert_eq!(lengths, vec![0, 0, 0]);
    assert_eq!(owners, 4);
}
""",
        hints=[
            "여러 스레드가 같은 Vec<String>을 읽게 하려면 소유권을 공유하는 스마트 포인터가 필요하다.",
            "Arc::new(data)로 감싸고 각 스레드에 Arc::clone(&shared)를 넘긴다. strong_count를 읽기 전에 모든 스레드가 clone을 들고 있도록 Barrier::new(thread_count + 1)로 동기화한다.",
            "1) shared = Arc::new(data), barrier = Arc::new(Barrier::new(n + 1)) 2) n개의 스레드 생성: clone 두 개를 move로 넘기고 barrier.wait() 뒤 data.len() 반환 3) spawn 후 owners = Arc::strong_count(&shared) 4) main도 barrier.wait() 5) join 결과와 owners 반환.",
        ],
        learned="Arc는 데이터를 복사하지 않고 여러 스레드가 같은 소유권을 나누게 하며, strong_count로 살아 있는 소유자 수를 관찰할 수 있다.",
        why="각 워커가 Arc::clone을 소유하고 Barrier 덕분에 main이 개수를 읽는 시점에 아무도 clone을 drop하지 않았다. 그래서 원본 1 + 워커 n = n+1이 된다.",
        compiler="Arc<Vec<String>>은 Send+Sync이므로 스레드 간 이동과 공유가 허용된다. Arc::clone은 &self만 필요하므로 여러 번 호출해도 소유권 충돌이 없다.",
        runtime="참조 카운트는 atomic 연산으로 증감한다. 마지막 Arc가 drop될 때 Vec<String>이 해제된다.",
        mistakes=["Arc 없이 Vec을 clone해 데이터를 복제하는 경우", "Barrier 없이 strong_count를 읽어 워커가 이미 끝난 경우를 계산하지 않는 경우", "Arc<T> 내부를 직접 변경하려다가 T가 불변이라는 점을 잊는 경우(내부 가변성은 Mutex 등과 함께)"],
        real_world="여러 태스크가 공유하는 설정, 캐시, 연결 풀, 주문장 스냅샷을 Arc로 감싸는 것이 Tokio 코드의 기본 패턴이다. 내부 변경이 필요하면 Arc<Mutex<T>>나 Arc<RwLock<T>>로 확장한다.",
    ),
    ex(
        id="006", slug="mutex_mutexguard", title="Mutex와 MutexGuard", difficulty="Beginner", kind="Implementation", time_minutes=7,
        objective="Arc<Mutex<usize>>를 여러 스레드에서 공유해 경쟁 조건 없이 카운터를 증가시킨다.",
        theory="Mutex<T>는 한 번에 하나의 스레드만 내부 값에 접근하게 한다. lock()은 MutexGuard<T>를 반환하고, guard가 drop될 때 잠금이 풀린다. Arc로 Mutex의 소유권을 공유하면 여러 스레드가 같은 카운터를 안전하게 갱신할 수 있다. increments를 threads개에 정확히 나누어 남는 몫까지 처리해야 한다.",
        apis=["std::sync::Mutex", "Mutex::lock", "MutexGuard", "Arc<Mutex<T>>"],
        requirements=["Arc<Mutex<usize>> 카운터를 thread_count개의 스레드에서 증가시키시오.", "총 증가 횟수는 정확히 increments가 되어야 하시오.", "thread_count가 0이면 0을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "원자적 타입(AtomicUsize)을 사용하지 말고 Mutex로 구현하시오."],
        manual_review=["Mutex::lock으로 임계 영역을 보호하는지 확인한다. 원자적 카운터로 바꾸면 동작은 같지만 이 문제의 학습 목표와 다르다."],
        tests=["single_thread", "multiple_threads_with_remainder", "many_increments", "zero_threads"],
        stub="""
use std::sync::{Arc, Mutex};

pub fn concurrent_counter(increments: usize, threads: usize) -> usize {
    todo!()
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};
use std::thread;

pub fn concurrent_counter(increments: usize, threads: usize) -> usize {
    if threads == 0 {
        return 0;
    }
    let counter = Arc::new(Mutex::new(0usize));
    let base = increments / threads;
    let remainder = increments % threads;
    let mut handles = Vec::with_capacity(threads);
    for idx in 0..threads {
        let counter = Arc::clone(&counter);
        let count = base + usize::from(idx < remainder);
        handles.push(thread::spawn(move || {
            for _ in 0..count {
                let mut guard = counter.lock().expect("counter mutex poisoned");
                *guard += 1;
            }
        }));
    }
    for handle in handles {
        handle.join().expect("counter worker panicked");
    }
    let total = *counter.lock().expect("counter mutex poisoned");
    total
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};
use std::thread;

pub fn concurrent_counter(increments: usize, threads: usize) -> usize {
    if threads == 0 {
        return 0;
    }
    // Wrong: each thread adds only the integer quotient, losing the remainder.
    let counter = Arc::new(Mutex::new(0usize));
    let mut handles = Vec::new();
    for _ in 0..threads {
        let counter = Arc::clone(&counter);
        let per_thread = increments / threads;
        handles.push(thread::spawn(move || {
            *counter.lock().unwrap() += per_thread;
        }));
    }
    for handle in handles {
        handle.join().unwrap();
    }
    let total = *counter.lock().unwrap();
    total
}
""",
        test=r"""
use exercise::concurrent_counter;

#[test]
fn single_thread() {
    assert_eq!(concurrent_counter(10, 1), 10);
    assert_eq!(concurrent_counter(0, 1), 0);
}

#[test]
fn multiple_threads_with_remainder() {
    assert_eq!(concurrent_counter(10, 3), 10);
    assert_eq!(concurrent_counter(100, 7), 100);
    assert_eq!(concurrent_counter(1, 4), 1);
}

#[test]
fn many_increments() {
    assert_eq!(concurrent_counter(16_000, 8), 16_000);
}

#[test]
fn zero_threads() {
    assert_eq!(concurrent_counter(10, 0), 0);
    assert_eq!(concurrent_counter(0, 0), 0);
}
""",
        hints=[
            "여러 스레드가 같은 카운터를 소유해야 하고, 동시에 값을 바꾸면 경쟁 조건이 생기므로 한 번에 하나만 접근하게 해야 한다.",
            "Arc::new(Mutex::new(0))을 만들고 각 스레드에 Arc::clone을 넘긴다. 스레드 안에서는 lock()으로 MutexGuard를 얻어 *guard += 1을 수행한다. increments를 threads로 나눈 몫과 나머지를 정확히 배분한다.",
            "1) threads == 0이면 0 2) base = increments / threads, rem = increments % threads 3) idx번째 스레드는 base + (idx < rem)번 증가 4) 모든 handle을 join 5) 마지막에 lock으로 값을 읽어 반환.",
        ],
        learned="공유 가변 상태는 Arc<Mutex<T>>로 감싸고, MutexGuard가 살아 있는 동안에만 임계 영역을 실행해야 한다는 것을 익혔다.",
        why="lock()은 다른 스레드가 guard를 drop할 때까지 기다린다. 각 증가 연산이 guard 안에서 읽기-수정-쓰기로 완료되므로 갱신 손실이 없다. 나머지 배분으로 정확히 increments번 증가한다.",
        compiler="Mutex<T>는 T: Send일 때 Sync이므로 Arc<Mutex<usize>>를 스레드 간 공유할 수 있다. MutexGuard는 DerefMut로 내부 값을 바꾸고 drop 시 자동으로 잠금을 해제한다.",
        runtime="경쟁이 있으면 OS가 스레드를 대기시키고, 잠금이 풀리면 깨운다. 임계 영역이 짧을수록 경합 비용이 줄어든다.",
        mistakes=["increments를 threads로 나눈 몫만 배분해 나머지를 잃는 경우", "lock을 너무 오래 잡아 병렬성을 떨어뜨리는 경우", "panic으로 Mutex가 poison된 뒤 unwrap이 연쇄 panic하는 경우"],
        real_world="공유 주문 ID 시퀀스, 통계 카운터, 작은 캐시를 여러 스레드/태스크에서 갱신할 때 쓰는 기본 형태다. Tokio에서는 임계 영역 안에 .await가 없다면 std::sync::Mutex가 보통 더 빠르다.",
    ),
    ex(
        id="007", slug="send_and_sync", title="Send와 Sync", difficulty="Beginner", kind="Prediction", time_minutes=6,
        objective="대표적인 타입들의 Send/Sync 여부를 예측하고, auto trait가 스레드 안전성과 어떻게 연결되는지 이해한다.",
        theory="Send는 값이 스레드 사이를 이동할 수 있음을, Sync는 &T가 여러 스레드에 공유될 수 있음을 나타내는 marker trait다. 대부분 자동으로 파생된다. Rc는 참조 카운트를 비원자적으로 바꾸므로 !Send, !Sync다. Cell은 &Cell로 값을 바꿀 수 있어 !Sync지만, 소유권째 옮기는 것은 가능하므로 T: Send이면 Send다. Arc<Mutex<T>>는 Send+Sync이고, std::sync::MutexGuard는 !Send다. 이 문제는 실행 전에 답을 예측해 구조체에 채우는 Prediction 유형이다.",
        apis=["std::marker::Send", "std::marker::Sync", "Rc<T>", "Cell<T>", "Arc<Mutex<T>>", "MutexGuard<'_, T>"],
        requirements=["Rc<i32>의 Send/Sync 여부를 채우시오.", "Cell<i32>의 Send/Sync 여부를 채우시오.", "Arc<Mutex<i32>>의 Send/Sync 여부를 채우시오.", "std::sync::MutexGuard<'_, i32>의 Send 여부를 채우시오."],
        constraints=["answers 함수의 반환 타입과 필드 이름을 변경하지 마시오.", "실제로 타입을 스레드에 넘겨 보는 우회 대신 타입의 성질을 근거로 답하시오."],
        tests=["rc_answers", "cell_answers", "arc_mutex_answers", "mutex_guard_answer"],
        stub="""
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SendSyncAnswers {
    pub rc_send: bool,
    pub rc_sync: bool,
    pub cell_send: bool,
    pub cell_sync: bool,
    pub arc_mutex_send: bool,
    pub arc_mutex_sync: bool,
    pub mutex_guard_send: bool,
}

pub fn answers() -> SendSyncAnswers {
    todo!()
}
""",
        solution=r"""
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SendSyncAnswers {
    pub rc_send: bool,
    pub rc_sync: bool,
    pub cell_send: bool,
    pub cell_sync: bool,
    pub arc_mutex_send: bool,
    pub arc_mutex_sync: bool,
    pub mutex_guard_send: bool,
}

pub fn answers() -> SendSyncAnswers {
    SendSyncAnswers {
        rc_send: false,
        rc_sync: false,
        cell_send: true,
        cell_sync: false,
        arc_mutex_send: true,
        arc_mutex_sync: true,
        mutex_guard_send: false,
    }
}
""",
        wrong=r"""
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SendSyncAnswers {
    pub rc_send: bool,
    pub rc_sync: bool,
    pub cell_send: bool,
    pub cell_sync: bool,
    pub arc_mutex_send: bool,
    pub arc_mutex_sync: bool,
    pub mutex_guard_send: bool,
}

pub fn answers() -> SendSyncAnswers {
    // Wrong: assumes any interior mutability type is Sync, and that a lock guard can move.
    SendSyncAnswers {
        rc_send: false,
        rc_sync: false,
        cell_send: true,
        cell_sync: true,
        arc_mutex_send: true,
        arc_mutex_sync: true,
        mutex_guard_send: true,
    }
}
""",
        test=r"""
use exercise::answers;

#[test]
fn rc_answers() {
    let a = answers();
    assert!(!a.rc_send);
    assert!(!a.rc_sync);
}

#[test]
fn cell_answers() {
    let a = answers();
    assert!(a.cell_send);
    assert!(!a.cell_sync);
}

#[test]
fn arc_mutex_answers() {
    let a = answers();
    assert!(a.arc_mutex_send);
    assert!(a.arc_mutex_sync);
}

#[test]
fn mutex_guard_answer() {
    let a = answers();
    assert!(!a.mutex_guard_send);
}
""",
        hints=[
            "Send는 소유권을 다른 스레드로 넘길 수 있는가, Sync는 &T를 여러 스레드가 동시에 쓸 수 있는가 하는 질문이다.",
            "Rc는 참조 카운트를 비원자적으로 수정한다. Cell은 &Cell만으로 값을 바꿀 수 있다. MutexGuard는 보통 특정 스레드가 획득한 잠금을 나타낸다. std의 MutexGuard는 !Send다.",
            "Rc: 둘 다 false. Cell<i32>: i32는 Send이므로 Cell도 Send, 하지만 !Sync. Arc<Mutex<i32>>: 소유권 공유와 상호 배제가 모두 안전하므로 둘 다 true. MutexGuard: false.",
        ],
        learned="Send/Sync는 데이터 레이스를 타입 수준에서 막는 auto trait이며, 내부 가변성(interior mutability)의 종류에 따라 결과가 달라진다는 것을 예측했다.",
        why="Rc의 비원자적 카운트는 두 스레드가 동시에 clone/drop하면 깨진다. Cell은 동기화 없이 공유 참조로 값을 바꿀 수 있어 !Sync다. Mutex는 한 번에 하나만 접근하게 해 Arc<Mutex<T>>를 안전하게 공유한다. std MutexGuard는 획득한 스레드와 잠금 해제가 묶여 있어 이동할 수 없다.",
        compiler="Send/Sync는 unsafe auto trait로, 필드들의 성질로부터 자동 파생된다. 컴파일러는 tokio::spawn 같은 곳에서 Future: Send를 요구해 데이터 레이스를 컴파일 타임에 차단한다.",
        runtime="이 문제는 런타임 동작이 아니라 타입 검사 규칙을 다룬다. Send/Sync 위반은 실행 중 오류가 아니라 컴파일 오류로 나타난다.",
        mistakes=["Cell과 Mutex를 모두 '내부 가변성'이라는 이유로 같은 성질로 취급하는 경우", "MutexGuard를 await 너머로 들고 가도 된다고 생각하는 경우", "Sync가 곧 Send라고 생각하는 경우(Cell이 반례)"],
        real_world="tokio::spawn은 Future + Send + 'static을 요구한다. 어떤 값을 async move 블록에 캡처할 수 있는지, 왜 Rc를 await 너머로 들고 가면 spawn이 거부되는지 판단하는 기준이 이 두 trait이다.",
    ),
    ex(
        id="008", slug="shared_counter", title="Shared Counter 종합 실습", difficulty="Intermediate", kind="Mini Project", time_minutes=12,
        objective="Arc<Mutex<usize>>를 캡슐화한 SharedCounter를 만들고, 여러 스레드에서 안전하게 사용한다.",
        theory="지금까지 배운 Arc, Mutex, move closure, thread::spawn, join을 조합한다. SharedCounter는 Clone 가능한 핸들이며, clone된 핸들은 같은 카운터를 공유한다. 내부 필드를 private으로 숨기고 increment/value 메서드만 노출하면 잠금 규율을 타입이 아닌 API 경계로도 지킬 수 있다.",
        apis=["#[derive(Clone)]", "Arc<Mutex<usize>>", "thread::spawn", "JoinHandle::join"],
        requirements=["SharedCounter::new는 0으로 초기화된 카운터를 만드시오.", "increment(&self, amount)는 공유 카운터를 amount만큼 증가시키시오.", "value(&self)는 현재 값을 반환하시오.", "Clone된 핸들은 같은 카운터를 공유해야 하시오.", "count_with_threads(threads, per_thread)는 모든 스레드가 끝난 뒤 총합을 반환하시오."],
        constraints=["구조체의 공개 API(이름, 시그니처)를 변경하지 마시오.", "Clone이 깊은 복사가 아니라 공유 핸들이 되도록 하시오."],
        manual_review=["increment가 lock을 잡은 상태에서만 값을 갱신하는지 확인한다."],
        tests=["new_starts_at_zero", "increment_adds_amount", "clones_share_state", "counts_with_threads", "boundary_values"],
        stub="""
use std::sync::{Arc, Mutex};

#[derive(Clone, Default)]
pub struct SharedCounter {
    inner: Arc<Mutex<usize>>,
}

impl SharedCounter {
    pub fn new() -> Self {
        todo!()
    }

    pub fn increment(&self, amount: usize) {
        todo!()
    }

    pub fn value(&self) -> usize {
        todo!()
    }
}

pub fn count_with_threads(threads: usize, per_thread: usize) -> usize {
    todo!()
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};
use std::thread;

#[derive(Clone, Default)]
pub struct SharedCounter {
    inner: Arc<Mutex<usize>>,
}

impl SharedCounter {
    pub fn new() -> Self {
        Self {
            inner: Arc::new(Mutex::new(0)),
        }
    }

    pub fn increment(&self, amount: usize) {
        let mut guard = self.inner.lock().expect("counter mutex poisoned");
        *guard += amount;
    }

    pub fn value(&self) -> usize {
        *self.inner.lock().expect("counter mutex poisoned")
    }
}

pub fn count_with_threads(threads: usize, per_thread: usize) -> usize {
    let counter = SharedCounter::new();
    let mut handles = Vec::with_capacity(threads);
    for _ in 0..threads {
        let counter = counter.clone();
        handles.push(thread::spawn(move || {
            for _ in 0..per_thread {
                counter.increment(1);
            }
        }));
    }
    for handle in handles {
        handle.join().expect("counter worker panicked");
    }
    counter.value()
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};
use std::thread;

#[derive(Clone, Default)]
pub struct SharedCounter {
    inner: Arc<Mutex<usize>>,
}

impl SharedCounter {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn increment(&self, _amount: usize) {
        // Wrong: ignores the requested amount.
        let mut guard = self.inner.lock().unwrap();
        *guard += 1;
    }

    pub fn value(&self) -> usize {
        *self.inner.lock().unwrap()
    }
}

pub fn count_with_threads(threads: usize, per_thread: usize) -> usize {
    // This happens to return the right total, but the counter itself is broken.
    threads * per_thread
}
""",
        test=r"""
use exercise::{count_with_threads, SharedCounter};

#[test]
fn new_starts_at_zero() {
    assert_eq!(SharedCounter::new().value(), 0);
}

#[test]
fn increment_adds_amount() {
    let counter = SharedCounter::new();
    counter.increment(1);
    counter.increment(5);
    counter.increment(36);
    assert_eq!(counter.value(), 42);
    counter.increment(0);
    assert_eq!(counter.value(), 42);
}

#[test]
fn clones_share_state() {
    let a = SharedCounter::new();
    let b = a.clone();
    a.increment(3);
    b.increment(4);
    assert_eq!(a.value(), 7);
    assert_eq!(b.value(), 7);
}

#[test]
fn counts_with_threads() {
    assert_eq!(count_with_threads(3, 100), 300);
    assert_eq!(count_with_threads(1, 7), 7);
    assert_eq!(count_with_threads(8, 1_000), 8_000);
}

#[test]
fn boundary_values() {
    assert_eq!(count_with_threads(0, 5), 0);
    assert_eq!(count_with_threads(4, 0), 0);
    assert_eq!(count_with_threads(0, 0), 0);
}
""",
        hints=[
            "SharedCounter는 Clone 가능한 핸들이어야 하고, clone끼리 같은 값을 봐야 한다. 내부에는 이미 Arc<Mutex<usize>> 필드가 있다.",
            "new는 Arc::new(Mutex::new(0))을 넣는다. increment는 lock()으로 guard를 얻어 *guard += amount. value는 lock 후 값을 복사한다. count_with_threads는 counter.clone()을 각 스레드로 move하고 per_thread번 increment(1)한 뒤 join한다.",
            "1) new: Self { inner: Arc::new(Mutex::new(0)) } 2) increment: let mut g = self.inner.lock().unwrap(); *g += amount; 3) value: *self.inner.lock().unwrap() 4) count_with_threads: counter 생성 → threads번 spawn(per_thread번 increment) → join → counter.value().",
        ],
        learned="공유 카운터를 캡슐화하고 Clone 가능한 핸들로 배포하는 전형적인 Rust 동시성 설계를 완성했다.",
        why="Clone은 Arc 참조 카운트만 늘리므로 모든 핸들이 같은 Mutex<usize>를 가리킨다. 모든 증가는 lock 안에서 직렬화되고, join 이후에 읽으므로 최종 값이 정확하다.",
        compiler="#[derive(Clone)]은 Arc<Mutex<usize>>의 Clone을 사용한다. handle을 move 클로저로 넘기면 'static이 만족되고, Raw pointer나 unsafe 없이도 데이터 레이스가 차단된다.",
        runtime="스레드마다 per_thread번 lock/unlock을 반복한다. 경합이 심하면 대기 시간이 늘어나므로 실무에서는 샤딩이나 원자적 카운터를 고려한다.",
        mistakes=["Clone을 유도했지만 내부에 Arc가 아닌 값을 두어 깊은 복사가 되는 경우", "increment에서 amount를 무시하거나 per_thread번 대신 threads번만 증가시키는 경우", "join 전에 value를 읽는 경우"],
        real_world="여러 세션/커넥션이 공유하는 메트릭 카운터, 체결 수 집계, 요청 수 제한기의 기초다. Tokio에서는 이 구조를 그대로 태스크 간에 공유하거나, 짧은 임계 영역이면 std::sync::Mutex를 유지한다.",
    ),
]
