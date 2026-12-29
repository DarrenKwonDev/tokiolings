from ._base import ex

CHAPTER = {
    "code": "05",
    "title": "Ownership in Async Rust",
    "dir": "05_ownership_in_async",
    "summary": "async 블록 캡처, async move, 'static/Send, Rc와 LocalSet",
    "intro": """
async 블록도 클로저처럼 주변 변수를 캡처한다. 기본적으로는 빌릴 수 있으면 빌리고, `async move`는 소유권을 Future 안으로 가져간다. `tokio::spawn`은 Future가 `'static + Send`일 것을 요구한다. 이 두 제약은 "태스크가 호출자보다 오래 살 수 있고, 다른 워커 스레드로 이동할 수 있다"는 런타임의 성질에서 나온다.

`Rc<T>`는 `!Send`이므로 spawn할 수 없지만, `current_thread` 런타임과 `LocalSet` 안에서는 `spawn_local`로 로컬 태스크를 만들 수 있다. 반대로 여러 스레드에서 공유하려면 `Arc<T>`를 사용한다. 이 챕터는 컴파일 오류 메시지를 읽고 소유권/스레드 경계를 조정하는 훈련이다.
""",
    "goals": [
        "async 블록이 &mut 참조를 빌려 캡처하고 await 후 빌림을 끝낼 수 있음을 이해한다.",
        "async move로 Future가 캡처 값을 소유하게 만들어 'static을 만족시킨다.",
        "빌린 &str을 spawn하려면 소유권을 먼저 확보해야 한다는 것을 이해한다.",
        "MutexGuard를 await 너머로 들고 가면 Future가 Send가 아니게 되는 이유를 설명한다.",
        "Rc는 LocalSet::spawn_local에서만, Arc는 spawn에서 사용한다는 차이를 설명한다.",
    ],
    "notes": "tokio::spawn의 제약은 Future + Send + 'static이다. 컴파일 오류에서 'borrowed data escapes', 'future cannot be sent between threads safely' 같은 메시지를 만나면 캡처한 값의 소유권과 타입을 먼저 의심하자.",
    "docs": [
        ("Tokio Tutorial - Spawning: 'static and Send", "https://tokio.rs/tokio/tutorial/spawning"),
        ("tokio::task::LocalSet", "https://docs.rs/tokio/latest/tokio/task/struct.LocalSet.html"),
        ("tokio::task::spawn_local", "https://docs.rs/tokio/latest/tokio/task/fn.spawn_local.html"),
        ("std::rc::Rc", "https://doc.rust-lang.org/std/rc/struct.Rc.html"),
    ],
}

EXERCISES = [
    ex(
        id="037", slug="async_block_capture", title="async block의 캡처", difficulty="Intermediate", kind="Implementation", time_minutes=6,
        objective="async 블록이 &mut 참조를 빌려 캡처하고 await 후 변경 결과가 원본에 남는 것을 확인한다.",
        theory="async 블록은 본문이 필요로 하는 방식으로 주변 변수를 캡처한다. `&mut Vec<i32>`를 push하는 async 블록은 그 참조를 빌려 캡처한다. await가 끝나면 빌림이 끝나고 원본 Vec에는 변경이 남아 있다. Future가 완료된 뒤에야 호출자가 buf를 다시 사용할 수 있다.",
        apis=["async block capturing &mut", "Vec::push", ".await"],
        requirements=["async 블록 안에서 buf.push(value)를 수행하고 buf.len()을 반환하시오.", "그 async 블록을 await해 새 길이를 반환하시오.", "호출자의 buf에 value가 실제로 추가되어야 하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "buf를 복제(clone)하여 작업하지 마시오."],
        manual_review=["buf를 직접 변경하는 async 블록을 만들고 await했는지 확인한다."],
        tests=["appends_and_returns_new_len", "works_repeatedly", "works_on_empty_buffer"],
        stub="""
pub async fn append_via_block(buf: &mut Vec<i32>, value: i32) -> usize {
    todo!()
}
""",
        solution=r"""
pub async fn append_via_block(buf: &mut Vec<i32>, value: i32) -> usize {
    let future = async {
        buf.push(value);
        buf.len()
    };
    future.await
}
""",
        wrong=r"""
pub async fn append_via_block(buf: &mut Vec<i32>, value: i32) -> usize {
    // Wrong: mutates a copy, so the caller's Vec never changes.
    let mut copy = buf.clone();
    copy.push(value + 1);
    copy.len()
}
""",
        test=r"""
use exercise::append_via_block;

#[tokio::test]
async fn appends_and_returns_new_len() {
    let mut buf = vec![1, 2];
    let len = append_via_block(&mut buf, 7).await;
    assert_eq!(len, 3);
    assert_eq!(buf, vec![1, 2, 7]);
}

#[tokio::test]
async fn works_repeatedly() {
    let mut buf = vec![10];
    assert_eq!(append_via_block(&mut buf, 20).await, 2);
    assert_eq!(append_via_block(&mut buf, 30).await, 3);
    assert_eq!(buf, vec![10, 20, 30]);
}

#[tokio::test]
async fn works_on_empty_buffer() {
    let mut buf = Vec::new();
    assert_eq!(append_via_block(&mut buf, -5).await, 1);
    assert_eq!(buf, vec![-5]);
}
""",
        hints=[
            "async 블록이 buf: &mut Vec<i32>를 빌려 캡처하면 블록 안에서 push할 수 있다. Future가 끝나면 빌림도 끝난다.",
            "let future = async { buf.push(value); buf.len() }; 그다음 future.await를 반환한다.",
            "1) async 블록 안에서 buf.push(value) 2) buf.len()을 블록의 마지막 값으로 3) future.await 반환.",
        ],
        learned="async 블록이 가변 참조를 빌려 캡처할 수 있고, await가 끝나면 원본에 변경이 남으며 호출자가 다시 buf를 사용할 수 있다는 것을 확인했다.",
        why="async 블록은 buf에 대한 &mut 참조를 캡처한다. Future가 await되어 완료되면 블록 안의 push가 실행되고 len이 반환된다. Future는 그 시점에 drop되어 빌림이 해제되므로 호출자가 buf를 읽을 수 있다.",
        compiler="Future는 buf를 빌린 동안만 살아 있다. future.await가 끝나기 전에 buf를 사용하려 하면 borrow checker가 막는다. clone을 하지 않으므로 원본 변경이 보장된다.",
        runtime="이 async 블록은 첫 poll에서 push와 len을 모두 실행하고 즉시 Ready를 반환한다.",
        mistakes=["async move를 붙여 &mut 참조 자체를 move해도 되지만, 원본 Vec을 move하려 하면 함수 인자와 충돌한다", "Future를 await하지 않고 버려 변경이 사라지는 경우", "block 안에서 push한 값을 반환하지 않아 길이와 내용이 어긋나는 경우"],
        real_world="비동기 함수에서 상태를 잠시 빌려 갱신하는 코드는 흔하다. 다만 Future를 await하지 않고 저장해 두면 빌림이 오래 유지되어 borrow checker 오류가 난다. 그럴 때는 소유권을 넘기는 async move를 고려한다.",
    ),
    ex(
        id="038", slug="async_move", title="async move", difficulty="Intermediate", kind="Implementation", time_minutes=6,
        objective="async move로 캡처한 String의 소유권을 Future에 넘겨 'static Future를 만들고 tokio::spawn할 수 있게 한다.",
        theory="`async move { ... }`는 캡처한 변수의 소유권을 Future 안으로 이동시킨다. 반환된 Future는 주변 스택에 묶이지 않으므로 'static이 되고 tokio::spawn에 넘길 수 있다. 반대로 기본 async 블록은 text를 빌리므로 함수가 끝나면 Future가 참조할 대상이 사라져 반환할 수 없다.",
        apis=["async move", "impl Future<Output = String>", "tokio::spawn"],
        requirements=["text의 소유권을 가져가 대문자로 변환하는 Future를 반환하시오.", "반환된 Future는 tokio::spawn에 넘길 수 있을 만큼 독립적('static)이어야 하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["async move 블록으로 text의 소유권을 Future 안으로 옮겼는지 확인한다. std::future::ready 같은 다른 방법으로 소유권만 확보해도 동작 테스트는 통과할 수 있다."],
        tests=["produces_uppercase", "owns_captured_text_after_spawn", "independent_futures"],
        stub="""
pub fn into_future(text: String) -> impl std::future::Future<Output = String> {
    // Initial placeholder: owns the text but does not transform it (and does not use async).
    std::future::ready(text)
}
""",
        solution=r"""
pub fn into_future(text: String) -> impl std::future::Future<Output = String> {
    async move { text.to_uppercase() }
}
""",
        wrong=r"""
pub fn into_future(text: String) -> impl std::future::Future<Output = String> {
    // Wrong: borrows `text`, so the returned future is not 'static and cannot be spawned.
    async { text.to_uppercase() }
}
""",
        test=r"""
use exercise::into_future;

#[tokio::test]
async fn produces_uppercase() {
    assert_eq!(into_future("tokio".to_string()).await, "TOKIO");
}

#[tokio::test]
async fn owns_captured_text_after_spawn() {
    let future = into_future("spawned".to_string());
    // spawn requires Future + Send + 'static. This only compiles if the future owns its text.
    let output = tokio::spawn(future).await.unwrap();
    assert_eq!(output, "SPAWNED");
}

#[tokio::test]
async fn independent_futures() {
    let a = into_future("alpha".to_string());
    let b = into_future("beta".to_string());
    let (x, y) = tokio::join!(a, b);
    assert_eq!((x.as_str(), y.as_str()), ("ALPHA", "BETA"));
}
""",
        hints=[
            "반환할 Future가 text를 빌리면 함수가 끝나는 순간 참조 대상이 사라진다. Future가 text를 소유하게 만들어야 한다.",
            "async 블록 앞에 move를 붙이면 text의 소유권이 Future로 이동한다. 반환 타입은 impl Future<Output = String>이다.",
            "1) async move { text.to_uppercase() }를 그대로 반환한다.",
        ],
        learned="async move가 캡처 값의 소유권을 Future로 옮겨 'static Future를 만들고, tokio::spawn 같은 곳에 넘길 수 있게 한다는 것을 익혔다.",
        why="async move 블록이 text: String을 소유한다. 따라서 Future는 함수의 스택 프레임과 무관하게 살아 있을 수 있고, spawn되어 다른 스레드에서 실행되어도 안전하다.",
        compiler="move가 없으면 반환된 Future가 지역 변수 text를 빌리므로 'cannot return value referencing function parameter' 오류가 난다. move가 있으면 Future: 'static + Send가 되어 spawn 테스트도 컴파일된다.",
        runtime="spawn된 Future는 워커 스레드에서 poll된다. String의 소유권이 Future에 있으므로 어느 스레드에서 실행되어도 안전하다.",
        mistakes=["move를 빼서 반환된 Future가 지역 변수를 빌리게 하는 경우", "text를 clone한 뒤 move해 불필요한 복사를 만드는 경우", "async move 블록 밖에서 text를 다시 사용하려 하는 경우"],
        real_world="tokio::spawn(async move { ... })는 Tokio 코드에서 가장 흔한 관용구다. 요청 데이터를 태스크로 넘길 때 move가 없으면 컴파일이 안 되는 이유를 이 문제로 체득할 수 있다.",
    ),
    ex(
        id="039", slug="static_bound", title="'static bound", difficulty="Intermediate", kind="Compile Fix", time_minutes=7,
        objective="빌린 &str을 tokio::spawn에 넘길 때 발생하는 'static 오류를 소유권 확보로 해결한다.",
        theory="tokio::spawn은 Future: 'static을 요구한다. &str은 호출자의 String을 빌린 참조이므로 함수가 반환된 뒤에는 유효하지 않을 수 있다. spawn할 Future 안에서 사용하려면 to_owned()/to_string()으로 소유한 String을 먼저 만들고, async move 블록으로 그 소유권을 넘겨야 한다. 함수는 JoinHandle<String>을 즉시 반환하므로 호출자는 원본 String을 곧바로 drop할 수 있다.",
        apis=["tokio::spawn", "'static bound", "str::to_owned", "JoinHandle<String>"],
        requirements=["컴파일 오류를 수정하시오.", "함수가 반환된 뒤 원본 &str의 소유자가 drop되어도 태스크가 정상 완료되어야 하시오.", "태스크는 호출 시점의 문자열 값을 그대로 반환해야 하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        tests=["outlives_the_borrow", "captures_value_at_call_time", "handles_unicode"],
        stub="""
use tokio::task::JoinHandle;

pub fn spawn_owned(text: &str) -> JoinHandle<String> {
    tokio::spawn(async {
        text.to_owned()
    })
}
""",
        solution=r"""
use tokio::task::JoinHandle;

pub fn spawn_owned(text: &str) -> JoinHandle<String> {
    let owned = text.to_owned();
    tokio::spawn(async move { owned })
}
""",
        wrong=r"""
use tokio::task::JoinHandle;

pub fn spawn_owned(text: &str) -> JoinHandle<String> {
    // Wrong: owns a copy, but lowercases it so the task output is changed.
    let owned = text.to_owned();
    tokio::spawn(async move { owned.to_lowercase() })
}
""",
        test=r"""
use exercise::spawn_owned;

#[tokio::test]
async fn outlives_the_borrow() {
    let handle = {
        let temporary = String::from("Order-42");
        spawn_owned(&temporary)
        // `temporary` is dropped here, before the handle is awaited.
    };
    assert_eq!(handle.await.unwrap(), "Order-42");
}

#[tokio::test]
async fn captures_value_at_call_time() {
    let mut source = String::from("First");
    let handle = spawn_owned(&source);
    source.push_str("-changed");
    assert_eq!(handle.await.unwrap(), "First");
}

#[tokio::test]
async fn handles_unicode() {
    let handle = spawn_owned("주문-체결");
    assert_eq!(handle.await.unwrap(), "주문-체결");
}
""",
        hints=[
            "tokio::spawn에 넘기는 Future는 'static이어야 한다. &str은 호출자의 String을 빌리므로 그 요구를 만족하지 못한다.",
            "spawn 전에 text.to_owned()로 소유한 String을 만들고, async move 블록으로 그 String을 Future 안으로 옮긴다.",
            "1) let owned = text.to_owned(); 2) tokio::spawn(async move { owned }) 반환.",
        ],
        learned="'static 제약은 Future가 호출자의 지역 데이터보다 오래 살 수 있기 때문에 필요하며, 빌린 데이터는 소유 데이터로 바꾼 뒤 move해야 한다는 것을 익혔다.",
        why="to_owned()가 호출 시점의 문자열을 복사해 독립적인 String을 만들고, async move가 그 소유권을 태스크로 넘긴다. 따라서 원본 &str의 소유자가 drop된 뒤에도 태스크는 자신의 String을 반환할 수 있다.",
        compiler="초기 코드는 E0521(borrowed data escapes outside of function) 또는 'static 관련 오류를 낸다. owned String은 move로 넘기면 Future가 'static이 되어 컴파일된다. 문자열을 빌린 채 spawn하면 어떤 식으로도 컴파일되지 않는다.",
        runtime="태스크는 호출자와 독립적으로 스케줄된다. 호출자가 원본 String을 drop하거나 변경해도 태스크가 가진 복사본에는 영향이 없다.",
        mistakes=["to_owned()를 하지 않고 &str을 그대로 spawn 블록에 캡처하는 경우", "to_owned()를 블록 안에서 호출하려는 경우(이미 빌린 참조를 캡처하므로 소용없다)", "to_string()/to_owned()를 지나치게 많이 호출해 불필요한 할당을 만드는 경우"],
        real_world="요청 핸들러에서 받은 &str 경로를 백그라운드 로깅/전송 태스크로 넘길 때 반드시 소유권을 확보해야 한다. 이때 Arc<str>이나 Bytes를 쓰면 복사 비용을 줄일 수 있다.",
    ),
    ex(
        id="040", slug="send_bound", title="Send bound", difficulty="Intermediate", kind="Compile Fix", time_minutes=8,
        objective="std::sync::MutexGuard를 await 너머로 들고 갈 때 Future가 Send가 아니게 되는 문제를 임계 영역 축소로 해결한다.",
        theory="tokio::spawn은 Future: Send를 요구한다. std::sync::MutexGuard는 Send가 아니므로, guard를 살려 둔 채 .await를 하면 그 지점을 포함한 Future 전체가 !Send가 된다. 해결책은 lock을 잡고 값을 갱신한 뒤 guard를 블록 끝에서 drop하고, 그 다음에 await하는 것이다. 이렇게 하면 임계 영역이 짧아져 경합도 줄어든다.",
        apis=["tokio::spawn", "std::sync::Mutex", "MutexGuard drop scope", "Send bound"],
        requirements=["컴파일 오류를 수정하시오.", "MutexGuard를 await 너머로 유지하지 마시오.", "카운터를 1 증가시킨 새 값을 태스크의 반환값으로 돌려주시오."],
        constraints=["함수 시그니처와 반환 타입을 변경하지 마시오."],
        manual_review=["yield_now().await가 임계 영역 바깥에 남아 있는지 확인한다."],
        tests=["returns_updated_value", "many_concurrent_increments", "starts_from_existing_value"],
        stub="""
use std::sync::{Arc, Mutex};
use tokio::task::JoinHandle;

pub fn spawn_increment(counter: Arc<Mutex<i32>>) -> JoinHandle<i32> {
    tokio::spawn(async move {
        let mut guard = counter.lock().expect("mutex poisoned");
        tokio::task::yield_now().await;
        *guard += 1;
        *guard
    })
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};
use tokio::task::JoinHandle;

pub fn spawn_increment(counter: Arc<Mutex<i32>>) -> JoinHandle<i32> {
    tokio::spawn(async move {
        let updated = {
            let mut guard = counter.lock().expect("mutex poisoned");
            *guard += 1;
            *guard
        };
        // The guard is gone before this await, so the future stays Send.
        tokio::task::yield_now().await;
        updated
    })
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};
use tokio::task::JoinHandle;

pub fn spawn_increment(counter: Arc<Mutex<i32>>) -> JoinHandle<i32> {
    tokio::spawn(async move {
        // Still wrong: the std MutexGuard is held across yield_now().await.
        let mut guard = counter.lock().unwrap();
        let updated = *guard + 1;
        tokio::task::yield_now().await;
        *guard = updated;
        updated
    })
}
""",
        test=r"""
use exercise::spawn_increment;
use std::sync::{Arc, Mutex};

#[tokio::test]
async fn returns_updated_value() {
    let counter = Arc::new(Mutex::new(0));
    let handle = spawn_increment(counter.clone());
    assert_eq!(handle.await.unwrap(), 1);
    assert_eq!(*counter.lock().unwrap(), 1);
}

#[tokio::test]
async fn many_concurrent_increments() {
    let counter = Arc::new(Mutex::new(0));
    let handles: Vec<_> = (0..8).map(|_| spawn_increment(counter.clone())).collect();
    let mut values = Vec::new();
    for handle in handles {
        values.push(handle.await.unwrap());
    }
    values.sort_unstable();
    assert_eq!(values, (1..=8).collect::<Vec<_>>());
    assert_eq!(*counter.lock().unwrap(), 8);
}

#[tokio::test]
async fn starts_from_existing_value() {
    let counter = Arc::new(Mutex::new(41));
    assert_eq!(spawn_increment(counter.clone()).await.unwrap(), 42);
    assert_eq!(*counter.lock().unwrap(), 42);
}
""",
        hints=[
            "컴파일러는 std::sync::MutexGuard가 Send가 아니어서 Future를 spawn할 수 없다고 말한다. guard가 await 지점을 넘어 살아 있지 않게 만들어야 한다.",
            "lock을 잡고 *guard += 1과 새 값 읽기를 작은 블록 { ... } 안에서 끝내 guard를 drop한 뒤, 그 블록 밖에서 yield_now().await를 호출한다.",
            "1) let updated = { let mut guard = counter.lock()...; *guard += 1; *guard }; 2) yield_now().await; 3) updated 반환.",
        ],
        learned="std::sync::MutexGuard를 await 너머로 들고 가면 Future가 !Send가 되어 tokio::spawn이 거부된다는 것과, 임계 영역을 좁혀 해결하는 방법을 익혔다.",
        why="guard가 블록 끝에서 drop되면 await 지점에서 Future가 들고 있는 상태에는 Arc<Mutex<i32>>만 남는다. Arc<Mutex<i32>>는 Send+Sync이므로 Future 전체가 Send가 된다. yield는 잠금 밖에서 일어나 다른 태스크를 막지 않는다.",
        compiler="std MutexGuard는 !Send다. guard가 await를 가로질러 살아 있으면 생성된 Future의 상태 기계에 포함되어 Future: !Send가 되고, tokio::spawn의 Send 요구사항을 위반해 컴파일 오류가 난다.",
        runtime="lock은 짧게 유지되고 await 중에는 잠금이 풀려 있다. 다른 태스크가 같은 counter를 잠글 수 있고, 여러 spawn_increment가 순서대로 1..8을 반환한다.",
        mistakes=["guard를 drop하지 않고 await하는 경우", "tokio::sync::Mutex로 바꾸면 컴파일은 되지만 std Mutex로 충분한 짧은 임계 영역에 불필요한 async 오버헤드를 더하는 경우", "lock().unwrap()이 poison panic을 낼 수 있음을 무시하는 경우"],
        real_world="공유 캐시/카운터를 std::sync::Mutex로 보호하면서 그 안에 await가 없는 것이 이상적이다. 만약 임계 영역 안에서 I/O를 해야 한다면 tokio::sync::Mutex를 사용하되 정말 필요한지 먼저 검토한다.",
    ),
    ex(
        id="041", slug="rc_and_await", title="Rc와 await", difficulty="Intermediate", kind="Debugging", time_minutes=7,
        objective="Rc가 !Send이므로 tokio::spawn에 넘길 수 없다는 것을 이해하고, current_thread 컨텍스트에서 join!으로 안전하게 사용한다.",
        theory="Rc<T>는 비원자적 참조 카운트를 사용하므로 !Send다. 따라서 tokio::spawn에는 넘길 수 없다. 하지만 현재 스레드에서만 실행되는 Future들(join!, LocalSet)은 Send를 요구하지 않으므로 Rc를 공유할 수 있다. 이 문제에서는 Rc<Vec<u64>>를 두 Future가 공유해 각자 합을 계산하고, join!으로 같은 태스크 안에서 실행한다.",
        apis=["std::rc::Rc", "Rc::clone", "tokio::join!", "!Send"],
        requirements=["values를 Rc<Vec<u64>>로 감싸 두 async 블록에 Rc::clone으로 공유하시오.", "두 블록의 합을 tokio::join!으로 실행해 더한 값을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "tokio::spawn을 사용하지 마시오.", "입력 Vec을 복제하지 마시오."],
        manual_review=["Rc를 그대로 공유하고 join!으로 실행했는지 확인한다."],
        tests=["doubles_sum", "handles_empty_input", "handles_large_values"],
        stub="""
use std::rc::Rc;

pub async fn local_rc_sum(values: Vec<u64>) -> u64 {
    todo!()
}
""",
        solution=r"""
use std::rc::Rc;

pub async fn local_rc_sum(values: Vec<u64>) -> u64 {
    let shared = Rc::new(values);
    let first_data = Rc::clone(&shared);
    let second_data = Rc::clone(&shared);
    let first = async move { first_data.iter().sum::<u64>() };
    let second = async move { second_data.iter().sum::<u64>() };
    let (a, b) = tokio::join!(first, second);
    a + b
}
""",
        wrong=r"""
use std::rc::Rc;

pub async fn local_rc_sum(values: Vec<u64>) -> u64 {
    // Wrong: Rc is !Send, so tokio::spawn rejects this future at compile time.
    let shared = Rc::new(values);
    tokio::spawn(async move { shared.iter().sum::<u64>() })
        .await
        .unwrap()
}
""",
        test=r"""
use exercise::local_rc_sum;

#[tokio::test]
async fn doubles_sum() {
    assert_eq!(local_rc_sum(vec![1, 2, 3]).await, 12);
    assert_eq!(local_rc_sum(vec![10, 20, 30, 40]).await, 200);
}

#[tokio::test]
async fn handles_empty_input() {
    assert_eq!(local_rc_sum(vec![]).await, 0);
}

#[tokio::test]
async fn handles_large_values() {
    let values: Vec<u64> = (0..1000).collect();
    let expected = values.iter().sum::<u64>() * 2;
    assert_eq!(local_rc_sum(values).await, expected);
}
""",
        hints=[
            "Rc는 참조 카운트를 비원자적으로 바꾸므로 스레드 사이를 이동할 수 없다. tokio::spawn은 Future: Send를 요구하므로 Rc를 캡처한 Future는 spawn할 수 없다.",
            "같은 태스크 안에서 여러 Future를 동시에 진행시키는 tokio::join!은 Send를 요구하지 않는다. Rc::new(values)를 만들고 Rc::clone을 두 async move 블록에 각각 넘긴다.",
            "1) shared = Rc::new(values) 2) a = Rc::clone(&shared), b = Rc::clone(&shared) 3) first = async move { a.iter().sum() }, second = async move { b.iter().sum() } 4) join!(first, second) 후 두 합을 더한다.",
        ],
        learned="Rc는 !Send이므로 spawn할 수 없지만 join!이나 LocalSet 같은 로컬 실행 문맥에서는 안전하게 공유할 수 있다는 것을 확인했다.",
        why="join!은 두 Future를 같은 태스크 안에서 poll하므로 다른 스레드로 보내지 않는다. 따라서 Rc 클론을 각 Future가 소유해도 데이터 레이스가 생기지 않는다. 두 Future가 각각 전체 합을 계산하므로 결과는 2*sum이다.",
        compiler="tokio::spawn을 사용하면 'Rc<Vec<u64>> cannot be sent between threads safely' 오류가 난다. join!은 Send를 요구하지 않으므로 Rc를 캡처한 Future 두 개를 받아들인다.",
        runtime="두 Future는 같은 스레드에서 번갈아 poll된다. Rc의 참조 카운트는 한 스레드에서만 바뀌므로 안전하다. #[tokio::test]의 기본 current_thread 런타임이 이 실행을 지원한다.",
        mistakes=["Rc를 쓴 채 tokio::spawn하려는 경우", "Rc를 Arc로 바꾸면 항상 더 좋다고 생각하는 경우(단일 스레드에서는 Rc가 더 저렴하다)", "Rc<RefCell<T>>를 여러 태스크에서 공유하려다 panic/컴파일 오류를 만나는 경우"],
        real_world="WASM, 단일 스레드 UI, LocalSet 기반 actor에서 Rc/RefCell 조합이 유용하다. 네트워크 서버처럼 멀티스레드 워커를 쓰는 곳에서는 Arc/Mutex 또는 메시지 패싱을 선택한다.",
    ),
    ex(
        id="042", slug="arc_shared_async", title="Arc를 이용한 공유", difficulty="Intermediate", kind="Implementation", time_minutes=8,
        objective="Arc<Vec<u64>>를 Barrier로 동기화한 두 태스크에 공유해 합을 병렬 계산하고 strong_count를 관찰한다.",
        theory="Arc<T>는 Send+Sync이므로 tokio::spawn된 태스크 사이에 안전하게 공유할 수 있다. 두 태스크가 각각 짝수/홀수 인덱스 원소의 합을 계산하게 하고, Barrier(3)으로 main과 두 태스크가 만나도록 한다. main은 Barrier에 도착하기 전에 Arc::strong_count를 읽어 두 태스크가 Arc clone을 들고 있음을 확인한다.",
        apis=["Arc::clone", "Arc::strong_count", "tokio::spawn", "tokio::sync::Barrier"],
        requirements=["values를 Arc<Vec<u64>>로 감싸 두 태스크에 Arc::clone으로 공유하시오.", "첫 태스크는 짝수 인덱스(0,2,4,...) 원소의 합, 둘째 태스크는 홀수 인덱스 원소의 합을 계산하시오.", "Barrier(3)으로 main과 두 태스크를 동기화하고, 대기 전에 읽은 Arc::strong_count를 owners로 반환하시오.", "반환값은 (두 합의 합, owners)다."],
        constraints=["함수 시그니처를 변경하지 마시오.", "Vec을 태스크마다 복제하지 마시오."],
        manual_review=["Arc::clone으로 공유했는지 확인한다. owners 테스트가 복제를 걸러낸다."],
        tests=["combines_parallel_sums", "reports_live_owners", "empty_values"],
        stub="""
use std::sync::Arc;

pub async fn arc_parallel_sums(values: Vec<u64>) -> (u64, usize) {
    todo!()
}
""",
        solution=r"""
use std::sync::Arc;
use tokio::sync::Barrier;

pub async fn arc_parallel_sums(values: Vec<u64>) -> (u64, usize) {
    let data = Arc::new(values);
    let barrier = Arc::new(Barrier::new(3));

    let even_data = Arc::clone(&data);
    let even_barrier = Arc::clone(&barrier);
    let even_task = tokio::spawn(async move {
        even_barrier.wait().await;
        even_data.iter().step_by(2).sum::<u64>()
    });

    let odd_data = Arc::clone(&data);
    let odd_barrier = Arc::clone(&barrier);
    let odd_task = tokio::spawn(async move {
        odd_barrier.wait().await;
        odd_data.iter().skip(1).step_by(2).sum::<u64>()
    });

    // Both tasks hold an Arc clone, and main holds the original: 3 owners.
    let owners = Arc::strong_count(&data);
    barrier.wait().await;
    let even = even_task.await.expect("even task panicked");
    let odd = odd_task.await.expect("odd task panicked");
    (even + odd, owners)
}
""",
        wrong=r"""
use std::sync::Arc;
use tokio::sync::Barrier;

pub async fn arc_parallel_sums(values: Vec<u64>) -> (u64, usize) {
    // Wrong: clones the Vec into each task and reports a single Arc owner.
    let barrier = Arc::new(Barrier::new(3));
    let even_values = values.clone();
    let b1 = Arc::clone(&barrier);
    let even_task = tokio::spawn(async move {
        b1.wait().await;
        even_values.iter().step_by(2).sum::<u64>()
    });
    let odd_values = values.clone();
    let b2 = Arc::clone(&barrier);
    let odd_task = tokio::spawn(async move {
        b2.wait().await;
        odd_values.iter().skip(1).step_by(2).sum::<u64>()
    });
    let owners = 1;
    barrier.wait().await;
    let even = even_task.await.unwrap();
    let odd = odd_task.await.unwrap();
    (even + odd, owners)
}
""",
        test=r"""
use exercise::arc_parallel_sums;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn combines_parallel_sums() {
    let result = tokio::time::timeout(Duration::from_secs(5), arc_parallel_sums(vec![1, 2, 3, 4, 5, 6]))
        .await
        .expect("arc_parallel_sums deadlocked");
    // even indices: 1+3+5=9, odd indices: 2+4+6=12
    assert_eq!(result, (21, 3));
}

#[tokio::test(start_paused = true)]
async fn reports_live_owners() {
    let result = tokio::time::timeout(Duration::from_secs(5), arc_parallel_sums(vec![10, 20]))
        .await
        .expect("arc_parallel_sums deadlocked");
    assert_eq!(result, (30, 3));
}

#[tokio::test(start_paused = true)]
async fn empty_values() {
    let result = tokio::time::timeout(Duration::from_secs(5), arc_parallel_sums(vec![]))
        .await
        .expect("arc_parallel_sums deadlocked");
    assert_eq!(result, (0, 3));
}
""",
        hints=[
            "Vec을 Arc로 감싸고 두 태스크에 Arc::clone을 넘긴다. 두 태스크가 Barrier에 도착하기 전에는 Arc clone이 살아 있으므로 main이 읽는 strong_count는 1(원본) + 2(태스크) = 3이다.",
            "tokio::sync::Barrier::new(3)을 Arc로 감싸 두 태스크와 main이 모두 wait().await 하도록 한다. 각 태스크는 Arc<Vec<u64>>에서 step_by(2)와 skip(1).step_by(2)로 합을 구한다.",
            "1) data = Arc::new(values), barrier = Arc::new(Barrier::new(3)) 2) even_task spawn (clone 두 개 move, wait 후 step_by(2).sum()) 3) odd_task spawn (wait 후 skip(1).step_by(2).sum()) 4) owners = Arc::strong_count(&data) 5) barrier.wait().await 6) 두 결과를 join해 (even+odd, owners) 반환.",
        ],
        learned="Arc<Vec<u64>>가 Send+Sync이므로 여러 Tokio 태스크에 공유될 수 있고, Barrier로 동기화하면 strong_count를 결정적으로 관찰할 수 있다는 것을 익혔다.",
        why="두 태스크가 Arc::clone을 소유하고 Barrier에서 대기하므로 main이 strong_count를 읽는 시점에는 세 소유자가 모두 살아 있다. Barrier가 모두를 동시에 출발시킨 뒤 각 태스크는 공유 Vec을 읽기만 하므로 안전하게 병렬 계산된다.",
        compiler="Arc<Vec<u64>>는 Send+Sync다. tokio::spawn의 Future는 Send + 'static이어야 하며, Arc clone을 move로 넘기면 이 조건을 만족한다. Vec을 clone하지 않으므로 데이터 복사가 없다.",
        runtime="Barrier는 마지막 참가자가 도착할 때 모든 대기자를 깨운다. 각 태스크는 서로 다른 워커에서 실행될 수 있지만 읽기 전용 접근이라 동기화가 필요 없다.",
        mistakes=["Barrier 없이 strong_count를 읽어 태스크가 이미 clone을 drop한 뒤의 값을 읽는 경우", "Arc를 clone하지 않고 두 태스크에 move하려는 경우", "Barrier 참가자 수를 잘못 세어 deadlock에 빠지는 경우"],
        real_world="공유 시세 스냅샷, 설정, 대용량 히스토리 데이터를 여러 태스크가 읽게 할 때 Arc가 기본이다. 내부 변경이 필요하면 Arc<Mutex<T>>, 읽기 위주면 Arc<RwLock<T>>를 사용한다.",
    ),
    ex(
        id="043", slug="local_set_spawn_local", title="LocalSet과 spawn_local", difficulty="Advanced", kind="Implementation", time_minutes=10,
        objective="LocalSet::spawn_local로 !Send인 Rc를 사용하는 로컬 태스크를 만들고 결과를 수집한다.",
        theory="tokio::task::spawn_local은 현재 스레드에 묶인 로컬 태스크를 만든다. Send를 요구하지 않으므로 Rc를 캡처할 수 있지만, 반드시 LocalSet::run_until 안에서 실행해야 한다. LocalSet은 current_thread 런타임과 함께 사용한다. 여기서는 Rc<Vec<u32>>를 두 로컬 태스크에 공유해 각자 합을 구하고, strong_count를 함께 반환한다.",
        apis=["tokio::task::LocalSet", "LocalSet::run_until", "tokio::task::spawn_local", "Rc::strong_count"],
        requirements=["LocalSet을 만들고 run_until 안에서 두 개의 spawn_local 태스크를 실행하시오.", "각 태스크는 Rc<Vec<u32>>의 전체 합을 계산하시오.", "두 합을 더한 값과 두 태스크가 Rc를 들고 있을 때의 Rc::strong_count를 (total, owners)로 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "tokio::spawn을 사용하지 마시오."],
        manual_review=["LocalSet::run_until과 spawn_local을 사용했는지 확인한다."],
        tests=["sums_with_local_tasks", "reports_rc_owners", "handles_empty_values"],
        stub="""
use std::rc::Rc;

pub async fn local_tasks(values: Vec<u32>) -> (u32, usize) {
    todo!()
}
""",
        solution=r"""
use std::rc::Rc;

pub async fn local_tasks(values: Vec<u32>) -> (u32, usize) {
    let shared = Rc::new(values);
    let local = tokio::task::LocalSet::new();
    local
        .run_until(async {
            let first_data = Rc::clone(&shared);
            let first = tokio::task::spawn_local(async move {
                first_data.iter().sum::<u32>()
            });
            let second_data = Rc::clone(&shared);
            let second = tokio::task::spawn_local(async move {
                second_data.iter().sum::<u32>()
            });
            let owners = Rc::strong_count(&shared);
            let a = first.await.expect("first local task panicked");
            let b = second.await.expect("second local task panicked");
            (a + b, owners)
        })
        .await
}
""",
        wrong=r"""
use std::rc::Rc;

pub async fn local_tasks(values: Vec<u32>) -> (u32, usize) {
    // Wrong: Rc is !Send, so tokio::spawn (which requires Send) cannot compile.
    let shared = Rc::new(values);
    let first_data = Rc::clone(&shared);
    let first = tokio::spawn(async move { first_data.iter().sum::<u32>() });
    let second_data = Rc::clone(&shared);
    let second = tokio::spawn(async move { second_data.iter().sum::<u32>() });
    let a = first.await.unwrap();
    let b = second.await.unwrap();
    (a + b, 1)
}
""",
        test=r"""
use exercise::local_tasks;

#[tokio::test]
async fn sums_with_local_tasks() {
    assert_eq!(local_tasks(vec![1, 2, 3, 4]).await, (20, 3));
    assert_eq!(local_tasks(vec![5]).await, (10, 3));
}

#[tokio::test]
async fn reports_rc_owners() {
    let (_, owners) = local_tasks(vec![1, 2, 3]).await;
    assert_eq!(owners, 3, "two local tasks + the original Rc");
}

#[tokio::test]
async fn handles_empty_values() {
    assert_eq!(local_tasks(vec![]).await, (0, 3));
}
""",
        hints=[
            "tokio::spawn은 Send를 요구하므로 Rc를 넘길 수 없다. 대신 현재 스레드에 묶인 spawn_local을 LocalSet 안에서 사용한다.",
            "let local = tokio::task::LocalSet::new(); local.run_until(async { ... }).await 안에서 tokio::task::spawn_local을 두 번 호출한다. Rc::clone을 각 태스크에 move하고 strong_count를 읽는다.",
            "1) shared = Rc::new(values) 2) LocalSet::new() 3) run_until 안에서 Rc clone 두 개로 spawn_local 두 개 생성 4) owners = Rc::strong_count(&shared) 5) 두 JoinHandle을 await해 합을 더하고 (total, owners) 반환.",
        ],
        learned="spawn_local과 LocalSet이 !Send 타입을 사용하는 로컬 태스크를 현재 스레드에 묶어 실행하는 방법을 제공한다는 것을 익혔다.",
        why="LocalSet은 로컬 태스크를 현재 스레드에서만 poll하므로 Rc를 태스크 사이에 공유해도 다른 스레드로 이동하지 않는다. 두 태스크가 Rc clone을 들고 있는 동안 main이 strong_count를 읽으면 3이다.",
        compiler="tokio::spawn을 쓰면 Rc<Vec<u32>> cannot be sent between threads safely 오류가 난다. spawn_local의 Future는 'static이지만 Send는 요구하지 않으므로 Rc를 캡처할 수 있다.",
        runtime="LocalSet은 current_thread 런타임에서 실행해야 한다. #[tokio::test]의 기본 런타임이 current_thread이므로 이 테스트가 동작한다. 멀티스레드 런타임에서 LocalSet을 쓰려면 run_until을 호출한 스레드에 로컬로 유지해야 한다.",
        mistakes=["tokio::spawn과 spawn_local을 혼동하는 경우", "LocalSet::run_until 밖에서 spawn_local을 호출해 panic하는 경우", "Rc를 여러 OS 스레드에서 공유하려는 경우"],
        real_world="단일 스레드 actor 시스템, WASM, 스레드 로컬 캐시/상태를 다루는 작업에서 LocalSet이 유용하다. 예를 들어 !Send인 레거시 클라이언트를 한 스레드에 가두고 비동기 인터페이스로 감쌀 때 사용한다.",
    ),
]
