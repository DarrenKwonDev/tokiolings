from ._base import ex

CHAPTER = {
    "code": "01",
    "title": "Future Fundamentals",
    "dir": "01_future_fundamentals",
    "summary": "async fn, lazy execution, Future::Output, async block, 소유권과 소비",
    "intro": """
`async fn`을 호출하면 본문이 바로 실행되는 것이 아니라 **Future**라는 값이 만들어진다. 이 Future는 누군가 `.await`하거나 executor가 poll하기 전까지 아무 일도 하지 않는다. 이 챕터에서는 런타임 내부로 들어가기 전에 Future의 가장 기본적인 성질만 하나씩 분리해서 관찰한다.

각 문제는 하나의 개념만 다룬다. `async fn`의 반환값, 지연 실행(lazy execution), `Future::Output`, `async` 블록, 소유권, Future의 일회성 소비, 일반 함수와 async 함수의 차이를 순서대로 확인한다. 테스트는 `#[tokio::test]`로 실행되지만 여러분이 작성하는 코드는 대부분 런타임 API를 직접 호출하지 않는다.
""",
    "goals": [
        "async fn 호출 결과가 Future이며 .await로 Output을 꺼낸다는 것을 설명한다.",
        "Future는 poll되기 전까지 부수 효과를 만들지 않는다(lazy)는 것을 관찰한다.",
        "async 블록이 지역 변수를 빌릴 수 있고, async move는 소유권을 가져간다는 것을 이해한다.",
        "하나의 Future는 한 번만 완료될 수 있으며 재사용하려면 새로 만들어야 한다.",
        "동기 함수와 async 함수의 실행 시점 차이를 구분한다.",
    ],
    "notes": "Future는 값이다. 변수에 담을 수 있고, drop할 수 있고, 한 번만 완료될 수 있다. `.await`는 Future를 소비해서 결과가 준비될 때까지 현재 작업을 양보하는 문법이다.",
    "docs": [
        ("std::future::Future", "https://doc.rust-lang.org/std/future/trait.Future.html"),
        ("Asynchronous Programming in Rust", "https://rust-lang.github.io/async-book/01_getting_started/04_async_await_primer.html"),
        ("Tokio Tutorial - Hello Tokio", "https://tokio.rs/tokio/tutorial/hello-tokio"),
    ],
}

EXERCISES = [
    ex(
        id="009", slug="async_fn_call", title="async fn 호출과 반환값", difficulty="Beginner", kind="Implementation", time_minutes=3,
        objective="async fn을 작성하고 호출 결과가 Future라는 것을 확인한다.",
        theory="async fn add_async(a, b)은 호출하면 Future<Output = i32>를 반환한다. 본문의 계산은 그 Future를 await(또는 poll)할 때 수행된다. async fn 안에서 값을 반환하려면 일반 함수처럼 마지막 표현식을 쓰면 된다.",
        apis=["async fn", ".await", "Future::Output"],
        requirements=["add_async(a, b)가 두 정수의 합을 반환하도록 구현하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        tests=["adds_positive_numbers", "handles_negative_and_zero", "composes_inside_async_context"],
        stub="""
pub async fn add_async(a: i32, b: i32) -> i32 {
    todo!()
}
""",
        solution=r"""
pub async fn add_async(a: i32, b: i32) -> i32 {
    a + b
}
""",
        wrong=r"""
pub async fn add_async(a: i32, b: i32) -> i32 {
    // Wrong operation.
    a - b
}
""",
        test=r"""
use exercise::add_async;

#[tokio::test]
async fn adds_positive_numbers() {
    assert_eq!(add_async(2, 3).await, 5);
    assert_eq!(add_async(100, 23).await, 123);
}

#[tokio::test]
async fn handles_negative_and_zero() {
    assert_eq!(add_async(-5, 5).await, 0);
    assert_eq!(add_async(-7, -8).await, -15);
    assert_eq!(add_async(0, 0).await, 0);
}

#[tokio::test]
async fn composes_inside_async_context() {
    let first = add_async(10, 20).await;
    let second = add_async(first, 12).await;
    assert_eq!(second, 42);
}
""",
        hints=[
            "async fn도 반환값을 지정하는 방법은 일반 함수와 같다. 다만 호출 결과는 값이 아니라 Future다.",
            "함수 본문에서 마지막 표현식이 i32가 되면 된다. 테스트에서는 .await로 결과를 꺼낸다.",
            "1) a + b를 반환한다. 별도의 await는 필요 없다.",
        ],
        learned="async fn을 호출하면 Future가 만들어지고, .await를 통해 Output을 얻는다는 기본 문법을 익혔다.",
        why="async fn은 호출 시 본문을 즉시 실행하지 않고 상태 기계를 담은 Future를 반환한다. 테스트의 .await가 그 Future를 완료시키고 i32 결과를 꺼낸다.",
        compiler="함수의 반환 타입은 i32로 선언되어 있지만 async fn의 실제 호출 결과 타입은 impl Future<Output = i32>다. .await가 Output 타입을 노출한다.",
        runtime="#[tokio::test]가 만든 런타임이 Future를 poll한다. 이 Future는 한 번 poll하면 바로 Ready(a + b)를 반환한다.",
        mistakes=["async fn을 호출하고 .await 없이 i32처럼 사용하려는 경우", "async fn 안에서 명시적인 return 없이 세미콜론을 붙여 ()를 반환하는 경우"],
        real_world="거의 모든 Tokio API가 async fn이다. 클라이언트 요청, 파일 읽기, 채널 송신 모두 호출만으로는 실행되지 않고 await해야 진행된다는 감각이 중요하다.",
    ),
    ex(
        id="010", slug="lazy_future", title="Lazy Execution", difficulty="Beginner", kind="Behavioral Experiment", time_minutes=5,
        objective="async fn 호출만으로는 본문이 실행되지 않고, await해야 부수 효과가 발생한다는 것을 실험으로 확인한다.",
        theory="Future는 lazy하다. `let fut = record(counter.clone());`는 Future 값만 만들 뿐 record 본문을 실행하지 않는다. fut.await를 만나야 본문이 실행된다. 따라서 Future를 만들고 drop하면 부수 효과는 전혀 없다.",
        apis=["Future 생성", ".await", "Arc<AtomicUsize>"],
        requirements=["record(counter) Future를 만드시오.", "run이 true일 때만 그 Future를 await하시오.", "최종 카운터 값을 반환하시오."],
        constraints=["함수 시그니처와 record 함수를 변경하지 마시오.", "run이 false일 때 record를 실행하지 마시오."],
        tests=["not_awaited_future_is_not_executed", "awaited_future_executes_once", "separate_calls_are_independent"],
        stub="""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn record(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub async fn run_lazy(counter: Arc<AtomicUsize>, run: bool) -> usize {
    todo!()
}
""",
        solution=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn record(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub async fn run_lazy(counter: Arc<AtomicUsize>, run: bool) -> usize {
    let future = record(counter.clone());
    if run {
        let _ = future.await;
    }
    counter.load(Ordering::SeqCst)
}
""",
        wrong=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn record(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub async fn run_lazy(counter: Arc<AtomicUsize>, run: bool) -> usize {
    // Wrong: awaits unconditionally, so the counter changes even when run == false.
    let _ = record(counter.clone()).await;
    counter.load(Ordering::SeqCst)
}
""",
        test=r"""
use exercise::run_lazy;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

#[tokio::test]
async fn not_awaited_future_is_not_executed() {
    let counter = Arc::new(AtomicUsize::new(0));
    let result = run_lazy(counter.clone(), false).await;
    assert_eq!(result, 0);
    assert_eq!(counter.load(Ordering::SeqCst), 0);
}

#[tokio::test]
async fn awaited_future_executes_once() {
    let counter = Arc::new(AtomicUsize::new(0));
    let result = run_lazy(counter.clone(), true).await;
    assert_eq!(result, 1);
    assert_eq!(counter.load(Ordering::SeqCst), 1);
}

#[tokio::test]
async fn separate_calls_are_independent() {
    let counter = Arc::new(AtomicUsize::new(0));
    assert_eq!(run_lazy(counter.clone(), false).await, 0);
    assert_eq!(run_lazy(counter.clone(), true).await, 1);
    assert_eq!(run_lazy(counter.clone(), false).await, 1);
    assert_eq!(run_lazy(counter.clone(), true).await, 2);
}
""",
        hints=[
            "record(counter)를 호출하는 것과 그 결과를 await하는 것은 다른 사건이다. 먼저 Future를 변수에 담아 보자.",
            "let future = record(counter.clone());로 Future만 만들고, if run { future.await; } 안에서만 소비한다. 카운터는 Arc이므로 clone을 넘겨도 원본을 읽을 수 있다.",
            "1) let future = record(counter.clone()); 2) if run { let _ = future.await; } 3) counter.load(Ordering::SeqCst) 반환.",
        ],
        learned="async fn 호출은 Future를 만들 뿐이며, 부수 효과는 await/poll 시점에만 발생한다는 것을 관찰했다.",
        why="run == false이면 Future는 한 번도 poll되지 않고 스코프 끝에서 drop된다. run == true이면 await가 record 본문을 실행해 카운터를 1 증가시킨다.",
        compiler="사용하지 않는 Future 변수는 경고만 낼 뿐 실행하지 않는다. .await는 Future를 소비하는 연산자다.",
        runtime="run == false일 때 런타임은 이 Future를 전혀 알지 못한다. await된 Future만 런타임이 poll한다.",
        mistakes=["Future를 만들면 async fn 본문이 백그라운드에서 이미 시작된다고 생각하는 경우", "let _ = record(...); 가 실행을 유발한다고 기대하는 경우", "await하지 않은 작업이 나중에 저절로 완료될 것이라 기대하는 경우"],
        real_world="네트워크 요청이나 DB 쿼리를 만든 뒤 await하지 않고 버리면 요청 자체가 나가지 않는다. 반대로 작업을 백그라운드에서 진행시키려면 tokio::spawn이나 JoinHandle이 필요하다.",
    ),
    ex(
        id="011", slug="future_output", title="Future의 Output", difficulty="Beginner", kind="Implementation", time_minutes=4,
        objective="서로 다른 Output 타입을 가진 Future들을 await해 하나의 튜플로 수집한다.",
        theory="Future 트레이트는 연관 타입 Output을 가진다. async fn의 반환 타입이 곧 그 Future의 Output이다. await 표현식의 타입은 Output이며, 여러 Future를 await해 각각의 Output을 조합할 수 있다.",
        apis=["Future::Output", "async fn", ".await"],
        requirements=["number(), label(), flag()를 각각 await하시오.", "그 Output들을 (i32, &'static str, bool) 튜플로 반환하시오."],
        constraints=["함수 시그니처와 세 async fn을 변경하지 마시오."],
        tests=["collects_outputs_in_order", "awaits_actual_values", "stable_across_calls"],
        stub="""
async fn number() -> i32 {
    40 + 2
}

async fn label() -> &'static str {
    "tokio"
}

async fn flag() -> bool {
    true
}

pub async fn collect_outputs() -> (i32, &'static str, bool) {
    todo!()
}
""",
        solution=r"""
async fn number() -> i32 {
    40 + 2
}

async fn label() -> &'static str {
    "tokio"
}

async fn flag() -> bool {
    true
}

pub async fn collect_outputs() -> (i32, &'static str, bool) {
    let n = number().await;
    let s = label().await;
    let b = flag().await;
    (n, s, b)
}
""",
        wrong=r"""
async fn number() -> i32 {
    40 + 2
}

async fn label() -> &'static str {
    "tokio"
}

async fn flag() -> bool {
    true
}

pub async fn collect_outputs() -> (i32, &'static str, bool) {
    // Wrong: hard-coded values instead of awaiting the futures.
    (0, "tokio", false)
}
""",
        test=r"""
use exercise::collect_outputs;

#[tokio::test]
async fn collects_outputs_in_order() {
    assert_eq!(collect_outputs().await, (42, "tokio", true));
}

#[tokio::test]
async fn awaits_actual_values() {
    let (number, label, flag) = collect_outputs().await;
    assert_eq!(number + 1, 43);
    assert_eq!(label.len(), 5);
    assert!(flag);
}

#[tokio::test]
async fn stable_across_calls() {
    assert_eq!(collect_outputs().await, collect_outputs().await);
}
""",
        hints=[
            "각 async fn은 호출하면 Future를 돌려준다. 그 Future의 Output은 함수의 반환 타입이다.",
            "number().await는 i32, label().await는 &'static str, flag().await는 bool을 만든다. 세 값을 순서대로 모아 튜플로 반환한다.",
            "1) let n = number().await; 2) let s = label().await; 3) let b = flag().await; 4) (n, s, b) 반환.",
        ],
        learned="Future의 Output 연관 타입이 await 표현식의 타입이 된다는 것을 확인했다.",
        why="세 async fn은 각각 다른 Output을 가진 Future를 반환한다. await는 각 Future를 완료시키고 Output 값을 꺼내며, 튜플은 그 값들을 순서대로 담는다.",
        compiler="await 표현식의 타입은 Future::Output과 같다. 튜플의 각 자리에 i32, &'static str, bool이 들어가는지 타입 검사기가 확인한다.",
        runtime="세 Future는 모두 즉시 Ready를 반환하므로 한 번의 poll로 완료된다. 실제 네트워크 I/O라면 Pending을 거쳐 나중에 Ready가 된다.",
        mistakes=["await 결과에 &를 붙이거나 참조를 반환하려다 수명 문제를 만드는 경우", "Output과 Future 타입 자체를 혼동하는 경우"],
        real_world="여러 비동기 호출의 결과를 조합해 응답 DTO를 만드는 일은 서버 코드의 일상이다. 각 호출의 Output 타입을 알고 있으면 join!/try_join!의 타입 추론도 쉬워진다.",
    ),
    ex(
        id="012", slug="async_block", title="async block", difficulty="Beginner", kind="Implementation", time_minutes=4,
        objective="async 블록으로 Future를 만들고 await해 결과를 얻는다.",
        theory="`async { ... }`는 async fn 없이도 즉시 Future를 만든다. 이 Future도 lazy하므로 .await해야 본문이 실행된다. async 블록은 주변 지역 변수를 필요에 따라 빌리거나 move할 수 있다.",
        apis=["async block", "let fut = async { ... }", ".await"],
        requirements=["async 블록 안에서 a + b를 계산하는 Future를 만드시오.", "그 Future를 await해 결과를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["표현식을 바로 반환하지 않고 async 블록으로 Future를 만든 뒤 await했는지 확인한다."],
        tests=["adds_two_numbers", "handles_negative_values", "works_with_large_values"],
        stub="""
pub async fn sum_with_block(a: i32, b: i32) -> i32 {
    todo!()
}
""",
        solution=r"""
pub async fn sum_with_block(a: i32, b: i32) -> i32 {
    let future = async { a + b };
    future.await
}
""",
        wrong=r"""
pub async fn sum_with_block(a: i32, b: i32) -> i32 {
    // Wrong operation (and no async block).
    a - b
}
""",
        test=r"""
use exercise::sum_with_block;

#[tokio::test]
async fn adds_two_numbers() {
    assert_eq!(sum_with_block(1, 2).await, 3);
    assert_eq!(sum_with_block(20, 22).await, 42);
}

#[tokio::test]
async fn handles_negative_values() {
    assert_eq!(sum_with_block(-10, 4).await, -6);
    assert_eq!(sum_with_block(-10, -4).await, -14);
}

#[tokio::test]
async fn works_with_large_values() {
    assert_eq!(sum_with_block(1_000_000, 2_000_000).await, 3_000_000);
}
""",
        hints=[
            "async fn 자체가 이미 async 블록이지만, 함수 안에서 독립적인 Future를 만들고 싶다면 async { ... }를 사용한다.",
            "let future = async { a + b }; 로 Future를 만든 뒤 future.await로 Output을 꺼낸다. a, b는 Copy이므로 블록이 빌려도 문제없다.",
            "1) let future = async { a + b }; 2) future.await를 반환한다.",
        ],
        learned="async 블록으로도 Future를 만들 수 있고, 그 Future 역시 await해야 실행된다는 것을 익혔다.",
        why="async { a + b }는 a와 b를 캡처한 Future를 만든다. future.await가 그 Future를 poll해 a+b를 계산한다.",
        compiler="async 블록의 타입은 이름 없는 Future 타입이며 Output은 i32다. 캡처 방식은 블록 본문이 요구하는 대로 컴파일러가 정한다.",
        runtime="이 Future는 첫 poll에서 즉시 Ready(a+b)를 반환한다.",
        mistakes=["async { ... }를 호출하듯 async { ... }()로 쓰는 경우", "블록 안에서 세미콜론을 붙여 Output이 ()가 되는 경우"],
        real_world="tokio::spawn(async move { ... })나 select!의 각 브랜치에서 async 블록을 자주 사용한다. 작은 작업을 Future로 감싸 채널이나 태스크에 넘길 때 유용하다.",
    ),
    ex(
        id="013", slug="future_and_ownership", title="Future와 소유권", difficulty="Intermediate", kind="Implementation", time_minutes=6,
        objective="async 블록이 값을 빌려 쓰는 Future를 만든 뒤, await 후에도 원래 소유자를 계속 사용할 수 있음을 확인한다.",
        theory="async 블록은 기본적으로 필요하면 주변 값을 빌린다. `async { text.len() }`는 text를 move하지 않고 &text를 캡처한다. await가 끝나면 빌림도 끝나므로 text를 다시 반환할 수 있다. 반면 `async move`는 text의 소유권을 Future 안으로 가져가므로 이후 text를 사용할 수 없다.",
        apis=["async block borrowing", "String::len", ".await"],
        requirements=["text의 바이트 길이를 async 블록으로 감싸 await하시오.", "원본 text와 길이를 함께 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "String을 복제하지 마시오."],
        tests=["returns_original_text_and_byte_length", "unicode_length_counts_bytes", "empty_string"],
        stub="""
pub async fn measure_and_return(text: String) -> (String, usize) {
    todo!()
}
""",
        solution=r"""
pub async fn measure_and_return(text: String) -> (String, usize) {
    let len = async { text.len() }.await;
    (text, len)
}
""",
        wrong=r"""
pub async fn measure_and_return(text: String) -> (String, usize) {
    // Wrong: counts Unicode scalar values (chars) instead of bytes.
    let len = text.chars().count();
    (text, len)
}
""",
        test=r"""
use exercise::measure_and_return;

#[tokio::test]
async fn returns_original_text_and_byte_length() {
    let (text, len) = measure_and_return("tokio".to_string()).await;
    assert_eq!(text, "tokio");
    assert_eq!(len, 5);
}

#[tokio::test]
async fn unicode_length_counts_bytes() {
    let input = "주문체결".to_string();
    let expected = input.len();
    assert!(expected > input.chars().count());
    let (text, len) = measure_and_return(input.clone()).await;
    assert_eq!(text, input);
    assert_eq!(len, expected);
}

#[tokio::test]
async fn empty_string() {
    let (text, len) = measure_and_return(String::new()).await;
    assert!(text.is_empty());
    assert_eq!(len, 0);
}
""",
        hints=[
            "async 블록이 text를 빌리기만 하면 await 후에도 text를 그대로 사용할 수 있다. move를 붙이면 소유권을 잃는다.",
            "let len = async { text.len() }.await; 로 길이를 구한 뒤 (text, len)을 반환한다. String::len은 바이트 길이를 센다.",
            "1) async 블록 안에서 text.len()을 평가 2) .await로 usize를 꺼냄 3) (text, len) 반환.",
        ],
        learned="async 블록이 기본적으로 빌림으로 캡처될 수 있고, await가 끝난 뒤 소유자를 다시 사용할 수 있다는 것을 확인했다.",
        why="async { text.len() }는 text를 읽기만 하므로 &text를 캡처한다. Future가 완료되어 drop되면 빌림이 끝나고, 이후 text를 move해 반환할 수 있다.",
        compiler="만약 async move { ... }로 작성하면 text가 Future 안으로 이동해 (text, len)에서 use of moved value 오류가 난다. 기본 캡처가 빌림으로 충분함을 타입 검사기가 판단한다.",
        runtime="Future는 한 번 poll되고 끝난 뒤 drop되어 빌림을 해제한다. String의 힙 버퍼는 반환된 text가 계속 소유한다.",
        mistakes=["async move를 습관적으로 붙여 소유권을 잃는 경우", "chars().count()와 len()을 혼동하는 경우", "await 이후에도 Future가 text를 빌리고 있다고 착각하는 경우"],
        real_world="비동기 함수에서 소유권을 유지한 채 잠깐 빌려 계산하는 일은 흔하다. borrow checker가 허용하는 범위를 이해하면 불필요한 clone을 줄일 수 있다.",
    ),
    ex(
        id="014", slug="future_reuse", title="Future의 중복 사용 및 소비", difficulty="Intermediate", kind="Compile Fix", time_minutes=7,
        objective="하나의 Future를 두 번 await하려 할 때의 컴파일 오류를 이해하고, 두 개의 독립적인 Future를 만들어 해결한다.",
        theory="await 연산자는 Future를 값으로 소비한다. Future는 보통 Unpin이 아니거나 내부 상태를 갖기 때문에 Copy가 아니며, 완료된 Future를 다시 poll하는 것은 정의되지 않은 동작으로 취급된다. 같은 작업을 두 번 하려면 Future를 복제하는 것이 아니라 새로 만들어야 한다. 이 문제의 초기 코드는 같은 fut를 두 번 await해서 컴파일되지 않는다.",
        apis=["Future consumption", "use of moved value", "async fn call"],
        requirements=["컴파일 오류를 수정하시오.", "next_value를 두 번 호출해 1과 2를 차례로 얻으시오.", "반환값 (first, second)와 카운터 증가 횟수가 모두 2가 되도록 하시오."],
        constraints=["함수 시그니처와 next_value를 변경하지 마시오."],
        tests=["returns_two_sequential_values", "counter_increments_twice"],
        stub="""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn next_value(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub async fn consume_two(counter: Arc<AtomicUsize>) -> (usize, usize) {
    let fut = next_value(counter);
    let first = fut.await;
    let second = fut.await;
    (first, second)
}
""",
        solution=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn next_value(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub async fn consume_two(counter: Arc<AtomicUsize>) -> (usize, usize) {
    let first = next_value(counter.clone()).await;
    let second = next_value(counter).await;
    (first, second)
}
""",
        wrong=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn next_value(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub async fn consume_two(counter: Arc<AtomicUsize>) -> (usize, usize) {
    // Wrong: awaits only once and reuses the first value.
    let first = next_value(counter).await;
    (first, first)
}
""",
        test=r"""
use exercise::consume_two;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

#[tokio::test]
async fn returns_two_sequential_values() {
    let counter = Arc::new(AtomicUsize::new(0));
    let values = consume_two(counter).await;
    assert_eq!(values, (1, 2));
}

#[tokio::test]
async fn counter_increments_twice() {
    let counter = Arc::new(AtomicUsize::new(0));
    let (first, second) = consume_two(counter.clone()).await;
    assert_ne!(first, second);
    assert_eq!(second, first + 1);
    assert_eq!(counter.load(Ordering::SeqCst), 2);
}
""",
        hints=[
            "컴파일러는 fut가 첫 번째 await에서 이동한 뒤 두 번째 await에서 다시 사용됐다고 알려준다. Future는 한 번 소비된다.",
            "하나의 Future를 두 번 쓰는 대신 next_value를 두 번 호출해 각각 await한다. counter는 Arc이므로 clone을 넘기거나 마지막에 원본을 넘길 수 있다.",
            "1) let first = next_value(counter.clone()).await; 2) let second = next_value(counter).await; 3) (first, second) 반환.",
        ],
        learned="Future는 일회용 상태 기계이며 await가 소유권을 소비한다. 반복 작업은 Future를 재사용하는 것이 아니라 새로 만들어야 한다.",
        why="next_value를 두 번 호출하면 독립적인 Future 두 개가 만들어지고, 각각 await되면서 카운터를 한 번씩 증가시킨다.",
        compiler="초기 코드는 E0382(use of moved value: fut)를 낸다. Future는 Copy가 아니므로 await 이후 원래 변수는 사용할 수 없다.",
        runtime="각 Future는 poll될 때 fetch_add를 한 번 수행한다. 두 Future는 서로 독립적이므로 결과가 1, 2로 증가한다.",
        mistakes=["Future를 clone하거나 재사용하려는 경우", "완료된 Future를 다시 poll하면 panic한다는 점을 모르는 경우", "Arc를 clone하지 않고 두 번 move하려는 경우"],
        real_world="재시도(retry) 로직에서 요청 Future를 재사용할 수 없다는 점은 중요하다. 재시도마다 새 요청 Future를 만들어야 하며, 이는 소유권과 부수 효과를 모두 이해해야 하는 주제다.",
    ),
    ex(
        id="015", slug="sync_vs_async_fn", title="일반 함수와 async 함수 비교", difficulty="Beginner", kind="Behavioral Experiment", time_minutes=5,
        objective="동기 함수 호출은 즉시 실행되지만 async 함수 호출은 await 전까지 실행되지 않는다는 차이를 관찰한다.",
        theory="일반 함수는 호출하는 순간 본문이 실행된다. async 함수는 호출 시 Future를 만들 뿐이다. 따라서 동기 함수 안에서 async fn을 호출하면 Future가 만들어질 뿐 실행되지 않는다. 이 차이를 카운터로 관찰한다.",
        apis=["async fn call vs .await", "Future drop", "Arc<AtomicUsize>"],
        requirements=["normal_call(counter)은 mark Future를 만들고 await하지 않은 채 버린 뒤 카운터 값을 반환하시오.", "async_call(counter)은 mark(counter).await의 결과를 반환하시오."],
        constraints=["함수 시그니처와 mark를 변경하지 마시오."],
        manual_review=["normal_call이 mark(counter) Future를 실제로 만들었다가 drop하는지 확인한다. 0을 하드코딩해도 테스트는 통과한다."],
        tests=["normal_call_does_not_execute_async_fn", "async_call_executes_async_fn", "combined_counter"],
        stub="""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn mark(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub fn normal_call(counter: Arc<AtomicUsize>) -> usize {
    todo!()
}

pub async fn async_call(counter: Arc<AtomicUsize>) -> usize {
    todo!()
}
""",
        solution=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn mark(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub fn normal_call(counter: Arc<AtomicUsize>) -> usize {
    let future = mark(counter.clone());
    drop(future);
    counter.load(Ordering::SeqCst)
}

pub async fn async_call(counter: Arc<AtomicUsize>) -> usize {
    mark(counter).await
}
""",
        wrong=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn mark(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub fn normal_call(counter: Arc<AtomicUsize>) -> usize {
    // Wrong: executes the side effect synchronously in a normal function.
    let _ = counter.fetch_add(1, Ordering::SeqCst);
    counter.load(Ordering::SeqCst)
}

pub async fn async_call(counter: Arc<AtomicUsize>) -> usize {
    mark(counter).await
}
""",
        test=r"""
use exercise::{async_call, normal_call};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

#[tokio::test]
async fn normal_call_does_not_execute_async_fn() {
    let counter = Arc::new(AtomicUsize::new(0));
    let observed = normal_call(counter.clone());
    assert_eq!(observed, 0);
    assert_eq!(counter.load(Ordering::SeqCst), 0);
}

#[tokio::test]
async fn async_call_executes_async_fn() {
    let counter = Arc::new(AtomicUsize::new(0));
    let produced = async_call(counter.clone()).await;
    assert_eq!(produced, 1);
    assert_eq!(counter.load(Ordering::SeqCst), 1);
}

#[tokio::test]
async fn combined_counter() {
    let counter = Arc::new(AtomicUsize::new(0));
    assert_eq!(normal_call(counter.clone()), 0);
    assert_eq!(async_call(counter.clone()).await, 1);
    assert_eq!(normal_call(counter.clone()), 1);
    assert_eq!(counter.load(Ordering::SeqCst), 1);
}
""",
        hints=[
            "normal_call은 동기 함수라서 .await를 쓸 수 없다. 그렇다고 mark를 호출하면 실행되는 것은 아니다.",
            "normal_call에서 let future = mark(counter.clone());처럼 Future만 만들고 drop한다. async_call에서는 mark(counter).await를 반환한다.",
            "1) normal_call: Future 생성 → drop → counter.load 반환 2) async_call: mark(counter).await.",
        ],
        learned="동기 함수는 호출 즉시 실행되지만 async fn은 Future를 만들 뿐이며, 실행 여부는 await/poll에 달려 있다는 것을 비교했다.",
        why="normal_call의 mark(counter) 호출은 Future 값만 생성하고 drop되므로 fetch_add는 실행되지 않는다. async_call은 await를 통해 Future를 poll하므로 side effect가 한 번 발생한다.",
        compiler="동기 함수에서는 async fn의 반환값이 Future 타입이라는 점이 드러난다. .await를 쓰려면 async 컨텍스트가 필요하다.",
        runtime="async_call은 테스트 런타임이 poll할 때 mark 본문을 실행한다. normal_call이 만든 Future는 런타임에 전달되지 않는다.",
        mistakes=["async fn을 호출하면 어딘가에서 백그라운드로 실행된다고 기대하는 경우", "동기 함수에서 Future를 저장해 두면 나중에 저절로 실행된다고 생각하는 경우"],
        real_world="동기 초기화 코드에서 async 클라이언트를 호출해 Future를 만들고 버리는 실수는 실제 장애로 이어진다. '호출'과 '실행'을 구분하는 감각이 Tokio 디버깅의 출발점이다.",
    ),
]
