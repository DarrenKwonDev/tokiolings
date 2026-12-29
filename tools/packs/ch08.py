from ._base import ex

CHAPTER = {
    "code": "08",
    "title": "Message Passing",
    "dir": "08_message_passing",
    "summary": "oneshot, request-response, enum Command, manager/actor, broadcast, watch, select, actor KV store",
    "intro": """
공유 메모리 대신 **메시지 패싱(message passing)** 으로 상태를 다루면 데이터 소유권이 명확해지고, 상태를 소유한 태스크가 모든 변경을 직렬화한다. Tokio는 이 패턴에 필요한 채널들을 제공한다.

- `oneshot`: 한 번만 값을 보내는 1회용 채널. 요청에 대한 응답에 적합하다.
- `mpsc`: 여러 생산자가 하나의 소유 태스크로 명령을 보낸다.
- `broadcast`: 하나의 생산자가 여러 구독자에게 같은 값을 복사해 보낸다.
- `watch`: 마지막 값 하나만 유지하고 구독자에게 변경을 알린다.

`enum Command`로 명령을 정의하면 채널 메시지가 타입 안전한 프로토콜이 된다. 모든 상태 변경은 소유 태스크 안에서 일어나므로 Mutex 없이도 데이터 레이스가 없다.
""",
    "goals": [
        "oneshot으로 한 번의 응답을 주고받는다.",
        "mpsc 요청 + oneshot 응답으로 request-response 패턴을 구현한다.",
        "enum Command로 여러 종류의 명령을 하나의 채널로 보낸다.",
        "상태를 소유한 manager/actor 태스크와 핸들 API를 설계한다.",
        "broadcast와 watch의 전달 의미 차이를 설명한다.",
        "select!로 여러 채널을 동시에 기다리고, actor-style KV store를 완성한다.",
    ],
    "notes": "mpsc + oneshot 조합은 Tokio에서 가장 흔한 actor 패턴이다. 명령을 보낸 쪽이 응답이 필요 없으면 oneshot을 생략할 수 있다.",
    "docs": [
        ("tokio::sync::oneshot", "https://docs.rs/tokio/latest/tokio/sync/oneshot/index.html"),
        ("tokio::sync::broadcast", "https://docs.rs/tokio/latest/tokio/sync/broadcast/index.html"),
        ("tokio::sync::watch", "https://docs.rs/tokio/latest/tokio/sync/watch/index.html"),
        ("Tokio Tutorial - Channels", "https://tokio.rs/tokio/tutorial/channels"),
    ],
}

EXERCISES = [
    ex(
        id="060", slug="oneshot", title="oneshot", difficulty="Beginner", kind="Implementation", time_minutes=5,
        objective="oneshot 채널로 한 번의 요청/응답을 주고받고, Sender가 drop된 경우를 Result로 처리한다.",
        theory="oneshot::channel()은 (Sender<T>, Receiver<T>)를 만든다. Sender::send(value)는 한 번만 성공하고, Receiver.await는 Result<T, RecvError>를 준다. Sender가 값을 보내지 않고 drop되면 RecvError가 발생한다. 요청을 보내고 응답을 한 번 받는 패턴에 적합하다.",
        apis=["tokio::sync::oneshot", "oneshot::channel", "Sender::send", "Receiver.await"],
        requirements=["receive_once(rx)는 응답 값을 2배로 만들어 반환하고, Sender가 drop되었으면 Err(\"sender dropped\")를 반환하시오.", "round_trip(value)은 내부에서 oneshot을 만들고 비동기 태스크가 value + 1을 보내게 한 뒤 receive_once의 결과를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        tests=["round_trip_values", "sender_dropped_is_error", "zero_and_negative"],
        stub="""
use tokio::sync::oneshot;

pub async fn receive_once(rx: oneshot::Receiver<i32>) -> Result<i32, &'static str> {
    todo!()
}

pub async fn round_trip(value: i32) -> Result<i32, &'static str> {
    todo!()
}
""",
        solution=r"""
use tokio::sync::oneshot;

pub async fn receive_once(rx: oneshot::Receiver<i32>) -> Result<i32, &'static str> {
    rx.await
        .map(|value| value * 2)
        .map_err(|_| "sender dropped")
}

pub async fn round_trip(value: i32) -> Result<i32, &'static str> {
    let (tx, rx) = oneshot::channel();
    tokio::spawn(async move {
        let _ = tx.send(value + 1);
    });
    receive_once(rx).await
}
""",
        wrong=r"""
use tokio::sync::oneshot;

pub async fn receive_once(rx: oneshot::Receiver<i32>) -> Result<i32, &'static str> {
    // Wrong: forgets to double the received value.
    rx.await.map_err(|_| "sender dropped")
}

pub async fn round_trip(value: i32) -> Result<i32, &'static str> {
    let (tx, rx) = oneshot::channel();
    tokio::spawn(async move {
        let _ = tx.send(value + 1);
    });
    receive_once(rx).await
}
""",
        test=r"""
use exercise::{receive_once, round_trip};
use tokio::sync::oneshot;

#[tokio::test]
async fn round_trip_values() {
    assert_eq!(round_trip(4).await, Ok(10));
    assert_eq!(round_trip(20).await, Ok(42));
}

#[tokio::test]
async fn sender_dropped_is_error() {
    let (tx, rx) = oneshot::channel::<i32>();
    drop(tx);
    assert_eq!(receive_once(rx).await, Err("sender dropped"));
}

#[tokio::test]
async fn zero_and_negative() {
    assert_eq!(round_trip(0).await, Ok(2));
    assert_eq!(round_trip(-3).await, Ok(-4));
    let (tx, rx) = oneshot::channel();
    tx.send(-7).unwrap();
    assert_eq!(receive_once(rx).await, Ok(-14));
}
""",
        hints=[
            "oneshot Receiver를 await하면 Result<T, RecvError>가 나온다. 값을 2배로 만들고 에러는 지정된 문자열로 바꾼다.",
            "receive_once: rx.await.map(|v| v * 2).map_err(|_| \"sender dropped\"). round_trip: oneshot::channel을 만들고 spawn한 태스크가 tx.send(value + 1)을 하게 한 뒤 receive_once(rx).await.",
            "1) receive_once: await → map(*2) → map_err 2) round_trip: (tx, rx) 생성 3) spawn(move || tx.send(value+1)) 4) receive_once(rx).await 반환.",
        ],
        learned="oneshot이 한 번의 값 전달과 Sender drop에 의한 실패를 Result로 표현한다는 것을 익혔다.",
        why="Sender가 value+1을 보내면 Receiver.await가 Ok(value+1)를 받고, receive_once가 2배로 만들어 Ok를 반환한다. Sender가 값을 보내지 않고 drop되면 oneshot Receiver는 RecvError를 내고 map_err가 지정된 Err로 바꾼다.",
        compiler="oneshot::Sender<i32>는 보통 한 번만 소비되며 send(self, value)가 Sender를 소유한다. Receiver의 await 결과는 Result<i32, RecvError>다.",
        runtime="Receiver는 값이 아직 없으면 Pending이 되고, Sender::send가 값을 넣으며 waker를 깨운다. 한 번 값이 전달되면 채널은 끝난다.",
        mistakes=["Sender를 두 번 사용하려는 경우(oneshot은 한 번만 보낼 수 있음)", "Sender를 drop한 뒤 recv 에러를 무시하고 unwrap하는 경우", "broadcast나 watch가 필요한 곳에 oneshot을 쓰는 경우(다회 전달 불가)"],
        real_world="mpsc로 요청을 보낼 때 응답을 돌려받을 oneshot을 함께 보내는 것이 액터 패턴의 표준이다. 이 챕터 뒤쪽의 actor KV store에서 이 조합을 사용한다.",
    ),
    ex(
        id="061", slug="request_response", title="Request-Response", difficulty="Intermediate", kind="Implementation", time_minutes=9,
        objective="mpsc로 요청을 보내고 각 요청에 포함된 oneshot으로 응답을 받는 request-response 패턴을 구현한다.",
        theory="요청 메시지 안에 응답용 oneshot::Sender를 넣어 보내면, 서버 태스크는 요청을 처리한 뒤 그 Sender로 결과를 돌려준다. 클라이언트는 요청을 보내면서 받은 oneshot Receiver를 모아 두었다가 나중에 await한다. 이렇게 하면 하나의 mpsc 채널로 여러 종류의 요청과 응답을 다중화할 수 있다.",
        apis=["mpsc::channel", "oneshot::channel", "tokio::spawn", "Request { value, reply }"],
        requirements=["capacity 4인 요청 채널을 만드시오.", "서버 태스크는 Request를 받을 때마다 value의 제곱을 reply로 보내시오.", "ask는 각 요청을 보내고 대응하는 oneshot Receiver를 모아, 입력 순서대로 결과 Vec<i32>를 반환하시오."],
        constraints=["함수 시그니처와 Request 구조체를 변경하지 마시오."],
        manual_review=["요청마다 oneshot reply 채널을 만들어 Request에 넣고, 서버가 그 reply로 응답하는지 확인한다."],
        tests=["squares_values_in_order", "empty_requests", "negative_values"],
        stub="""
use tokio::sync::{mpsc, oneshot};

pub struct Request {
    pub value: i32,
    pub reply: oneshot::Sender<i32>,
}

pub async fn ask(requests: Vec<i32>) -> Result<Vec<i32>, &'static str> {
    todo!()
}
""",
        solution=r"""
use tokio::sync::{mpsc, oneshot};

pub struct Request {
    pub value: i32,
    pub reply: oneshot::Sender<i32>,
}

pub async fn ask(requests: Vec<i32>) -> Result<Vec<i32>, &'static str> {
    let (tx, mut rx) = mpsc::channel::<Request>(4);
    let server = tokio::spawn(async move {
        while let Some(request) = rx.recv().await {
            let _ = request.reply.send(request.value * request.value);
        }
    });

    let mut replies = Vec::with_capacity(requests.len());
    for value in requests {
        let (reply_tx, reply_rx) = oneshot::channel();
        tx.send(Request { value, reply: reply_tx })
            .await
            .map_err(|_| "server stopped")?;
        replies.push(reply_rx);
    }
    drop(tx);

    let mut results = Vec::with_capacity(replies.len());
    for reply_rx in replies {
        results.push(reply_rx.await.map_err(|_| "server dropped reply")?);
    }
    server.await.map_err(|_| "server panicked")?;
    Ok(results)
}
""",
        wrong=r"""
use tokio::sync::{mpsc, oneshot};

pub struct Request {
    pub value: i32,
    pub reply: oneshot::Sender<i32>,
}

pub async fn ask(requests: Vec<i32>) -> Result<Vec<i32>, &'static str> {
    let (tx, mut rx) = mpsc::channel::<Request>(4);
    let server = tokio::spawn(async move {
        while let Some(request) = rx.recv().await {
            // Wrong: doubles instead of squaring.
            let _ = request.reply.send(request.value * 2);
        }
    });
    let mut replies = Vec::new();
    for value in requests {
        let (reply_tx, reply_rx) = oneshot::channel();
        tx.send(Request { value, reply: reply_tx }).await.map_err(|_| "server stopped")?;
        replies.push(reply_rx);
    }
    drop(tx);
    let mut results = Vec::new();
    for reply_rx in replies {
        results.push(reply_rx.await.map_err(|_| "server dropped reply")?);
    }
    server.await.map_err(|_| "server panicked")?;
    Ok(results)
}
""",
        test=r"""
use exercise::ask;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn squares_values_in_order() {
    let result = tokio::time::timeout(Duration::from_secs(5), ask(vec![1, 2, 3, 4, 5]))
        .await
        .expect("ask timed out")
        .unwrap();
    assert_eq!(result, vec![1, 4, 9, 16, 25]);
}

#[tokio::test(start_paused = true)]
async fn empty_requests() {
    let result = tokio::time::timeout(Duration::from_secs(5), ask(vec![]))
        .await
        .expect("ask timed out")
        .unwrap();
    assert!(result.is_empty());
}

#[tokio::test(start_paused = true)]
async fn negative_values() {
    let result = tokio::time::timeout(Duration::from_secs(5), ask(vec![-3, -1, 0, 7]))
        .await
        .expect("ask timed out")
        .unwrap();
    assert_eq!(result, vec![9, 1, 0, 49]);
}
""",
        hints=[
            "요청마다 oneshot::channel()을 만들어 Sender는 Request.reply에 넣고 Receiver는 Vec에 보관한다. 서버는 reply.send(value * value)를 호출한다.",
            "for value in requests { let (reply_tx, reply_rx) = oneshot::channel(); tx.send(Request { value, reply: reply_tx }).await...; replies.push(reply_rx); } drop(tx); 그다음 replies를 순서대로 await한다.",
            "1) 요청 mpsc channel(4) 2) server spawn: while let Some(req) = rx.recv().await { req.reply.send(req.value * req.value) } 3) 각 요청에 oneshot 만들어 send하고 receiver 저장 4) drop(tx) 5) receiver들을 순서대로 await 6) server.await 후 Ok(results).",
        ],
        learned="mpsc 요청에 oneshot 응답 채널을 실어 보내면 하나의 채널로 다중화된 request-response를 구현할 수 있다는 것을 익혔다.",
        why="각 요청은 자신만의 oneshot Sender를 가지고 서버로 이동한다. 서버는 받은 순서대로 제곱을 계산해 해당 Sender로 보내고, 클라이언트는 FIFO 순서로 저장한 Receiver들을 await해 입력 순서와 같은 결과를 얻는다.",
        compiler="Request는 oneshot::Sender<i32>를 포함하므로 Send다. mpsc::Sender<Request>는 요청을 보낼 때 Request의 소유권을 이동시키고, Receiver는 서버 태스크가 소유한다.",
        runtime="서버는 요청이 없으면 rx.recv().await에서 Pending으로 대기한다. 클라이언트가 tx를 drop하면 서버 루프가 None을 받고 종료한다.",
        mistakes=["응답 Receiver를 await하지 않고 버려 서버의 reply.send가 실패하게 만드는 경우", "모든 요청을 보낸 뒤에야 응답을 받으려다 bounded 채널이 가득 차 deadlock이 나는 경우(서버는 동시에 돌고 있으므로 여기서는 괜찮다)", "응답 순서를 입력 순서와 다르게 저장하는 경우"],
        real_world="액터에게 명령을 보내고 결과를 기다리는 패턴, RPC-over-channel, 데이터베이스 커넥션 풀의 요청 처리 등에 널리 쓰인다. 응답이 필요 없으면 oneshot을 생략한다.",
    ),
    ex(
        id="062", slug="enum_command", title="enum 기반 Command", difficulty="Intermediate", kind="Implementation", time_minutes=10,
        objective="enum Command로 Set/Get/Delete를 정의하고, mpsc Receiver를 소유한 태스크가 HashMap을 조작하게 한다.",
        theory="채널로 여러 종류의 작업을 보내려면 enum으로 명령을 정의한다. 각 variant는 필요한 데이터를 필드로 가진다. Get처럼 응답이 필요한 명령은 oneshot::Sender를 함께 담는다. 서버는 match로 variant를 분기해 HashMap을 조작하고, Get에는 reply.send로 값을 돌려준다. 상태는 서버만 소유하므로 외부 동기화가 필요 없다.",
        apis=["enum Command", "match", "mpsc::Receiver", "oneshot::Sender", "HashMap"],
        requirements=["run_store는 rx.recv().await로 Command를 하나씩 처리하시오.", "Set { key, value }는 저장/덮어쓰기, Get { key, reply }는 현재 값(Option<i32>)을 reply로 전송, Delete { key }는 키를 제거하시오.", "Receiver가 None을 반환하면 현재 HashMap을 반환하시오."],
        constraints=["함수 시그니처와 Command enum을 변경하지 마시오."],
        manual_review=["Delete variant가 실제로 HashMap에서 키를 제거하는지 확인한다."],
        tests=["set_get_delete_roundtrip", "initial_store_is_kept", "closes_when_all_senders_drop"],
        stub="""
use std::collections::HashMap;
use tokio::sync::{mpsc, oneshot};

#[derive(Debug)]
pub enum Command {
    Set { key: String, value: i32 },
    Get { key: String, reply: oneshot::Sender<Option<i32>> },
    Delete { key: String },
}

pub async fn run_store(
    mut rx: mpsc::Receiver<Command>,
    mut store: HashMap<String, i32>,
) -> HashMap<String, i32> {
    todo!()
}
""",
        solution=r"""
use std::collections::HashMap;
use tokio::sync::{mpsc, oneshot};

#[derive(Debug)]
pub enum Command {
    Set { key: String, value: i32 },
    Get { key: String, reply: oneshot::Sender<Option<i32>> },
    Delete { key: String },
}

pub async fn run_store(
    mut rx: mpsc::Receiver<Command>,
    mut store: HashMap<String, i32>,
) -> HashMap<String, i32> {
    while let Some(command) = rx.recv().await {
        match command {
            Command::Set { key, value } => {
                store.insert(key, value);
            }
            Command::Get { key, reply } => {
                let _ = reply.send(store.get(&key).copied());
            }
            Command::Delete { key } => {
                store.remove(&key);
            }
        }
    }
    store
}
""",
        wrong=r"""
use std::collections::HashMap;
use tokio::sync::{mpsc, oneshot};

#[derive(Debug)]
pub enum Command {
    Set { key: String, value: i32 },
    Get { key: String, reply: oneshot::Sender<Option<i32>> },
    Delete { key: String },
}

pub async fn run_store(
    mut rx: mpsc::Receiver<Command>,
    mut store: HashMap<String, i32>,
) -> HashMap<String, i32> {
    while let Some(command) = rx.recv().await {
        match command {
            Command::Set { key, value } => {
                store.insert(key, value);
            }
            Command::Get { key, reply } => {
                let _ = reply.send(store.get(&key).copied());
            }
            // Wrong: Delete is ignored, so deleted keys stay in the store.
            Command::Delete { key: _ } => {}
        }
    }
    store
}
""",
        test=r"""
use exercise::{run_store, Command};
use std::collections::HashMap;
use tokio::sync::{mpsc, oneshot};

async fn get(tx: &mpsc::Sender<Command>, key: &str) -> Option<i32> {
    let (reply, rx) = oneshot::channel();
    tx.send(Command::Get { key: key.to_string(), reply }).await.unwrap();
    rx.await.unwrap()
}

#[tokio::test]
async fn set_get_delete_roundtrip() {
    let (tx, rx) = mpsc::channel(4);
    let task = tokio::spawn(run_store(rx, HashMap::new()));

    tx.send(Command::Set { key: "a".into(), value: 1 }).await.unwrap();
    tx.send(Command::Set { key: "b".into(), value: 2 }).await.unwrap();
    assert_eq!(get(&tx, "a").await, Some(1));

    tx.send(Command::Set { key: "a".into(), value: 3 }).await.unwrap();
    assert_eq!(get(&tx, "a").await, Some(3));
    assert_eq!(get(&tx, "missing").await, None);

    tx.send(Command::Delete { key: "a".into() }).await.unwrap();
    assert_eq!(get(&tx, "a").await, None);
    drop(tx);

    let final_store = task.await.unwrap();
    let mut keys: Vec<String> = final_store.keys().cloned().collect();
    keys.sort();
    assert_eq!(keys, vec!["b".to_string()]);
    assert_eq!(final_store.get("b"), Some(&2));
}

#[tokio::test]
async fn initial_store_is_kept() {
    let (tx, rx) = mpsc::channel(4);
    let initial = HashMap::from([("x".to_string(), 10)]);
    let task = tokio::spawn(run_store(rx, initial));
    assert_eq!(get(&tx, "x").await, Some(10));
    tx.send(Command::Set { key: "y".into(), value: 20 }).await.unwrap();
    assert_eq!(get(&tx, "y").await, Some(20));
    drop(tx);
    let final_store = task.await.unwrap();
    assert_eq!(final_store.len(), 2);
}

#[tokio::test]
async fn closes_when_all_senders_drop() {
    let (tx, rx) = mpsc::channel(4);
    let task = tokio::spawn(run_store(rx, HashMap::from([("keep".into(), 7)])));
    drop(tx);
    let final_store = task.await.unwrap();
    assert_eq!(final_store.get("keep"), Some(&7));
}
""",
        hints=[
            "run_store는 while let Some(command) = rx.recv().await로 명령을 받고 match로 Set/Get/Delete를 처리한다. Get에서는 reply.send로 결과를 돌려준다.",
            "Command::Set { key, value } => { store.insert(key, value); } Command::Get { key, reply } => { let _ = reply.send(store.get(&key).copied()); } Command::Delete { key } => { store.remove(&key); }",
            "1) while let Some(command) = rx.recv().await 2) match command로 세 variant 처리 3) 루프가 끝나면 store 반환.",
        ],
        learned="enum Command와 match를 사용하면 하나의 채널로 서로 다른 종류의 상태 변경/조회 명령을 타입 안전하게 보낼 수 있다는 것을 익혔다.",
        why="Set은 HashMap에 삽입/덮어쓰기, Get은 현재 값을 복사해 oneshot으로 응답, Delete는 remove로 제거한다. 모든 변경이 run_store 태스크 안에서 순서대로 일어나므로 경쟁 조건이 없다. Sender가 모두 drop되면 루프가 끝나 최종 store가 반환된다.",
        compiler="match는 Command의 모든 variant를 다뤄야 컴파일된다(exhaustive). Get의 reply: oneshot::Sender<Option<i32>> 타입이 응답 타입을 강제한다.",
        runtime="run_store는 명령이 없으면 rx.recv().await에서 Pending으로 기다린다. 각 명령 처리는 await 없이 즉시 끝나므로 한 번에 하나씩 순서대로 처리된다.",
        mistakes=["Delete에서 remove를 호출하지 않아 삭제가 반영되지 않는 경우", "Get 응답을 보내지 않아 클라이언트의 oneshot Receiver가 영원히 기다리는 경우", "reply.send의 실패(클라이언트가 응답을 버린 경우)를 무시하지 않고 서버를 panic시키는 경우"],
        real_world="액터 기반 저장소, 주문 관리 태스크, 설정 서비스 등 상태를 소유한 태스크에 명령을 보내는 표준 형태다. Chapter 13의 OMS와 Matching Engine도 이 패턴을 사용한다.",
    ),
    ex(
        id="063", slug="manager_task", title="Manager Task", difficulty="Intermediate", kind="Implementation", time_minutes=10,
        objective="상태를 소유한 manager 태스크가 Increment/Get 명령을 처리하고, 응답 실패에도 계속 동작하게 한다.",
        theory="Manager Task는 자신만 상태를 변경하는 태스크다. 클라이언트는 mpsc로 명령을 보내고, Increment는 누적 결과를, Get은 현재 값을 oneshot으로 돌려받는다. 클라이언트가 응답 채널을 버려 reply.send가 실패해도 manager는 계속 다음 명령을 처리해야 한다. 채널이 닫히면 manager는 최종 값을 반환하고 종료한다.",
        apis=["mpsc::Receiver", "oneshot::Sender", "while let Some", "state ownership"],
        requirements=["run_manager는 count=0에서 시작해 Increment { by, reply }마다 count += by 후 새 count를 reply로 보내시오.", "Get { reply }는 현재 count를 reply로 보내시오.", "reply.send 실패는 무시하고 계속 진행하시오.", "Receiver가 닫히면 최종 count를 반환하시오."],
        constraints=["함수 시그니처와 ManagerCommand enum을 변경하지 마시오."],
        manual_review=["reply.send의 Result를 무시(let _ =)해 클라이언트가 사라져도 manager가 계속 동작하는지 확인한다."],
        tests=["increments_accumulate", "negative_increments", "dropped_reply_is_ignored", "no_commands"],
        stub="""
use tokio::sync::{mpsc, oneshot};

pub enum ManagerCommand {
    Increment { by: i64, reply: oneshot::Sender<i64> },
    Get { reply: oneshot::Sender<i64> },
}

pub async fn run_manager(mut rx: mpsc::Receiver<ManagerCommand>) -> i64 {
    todo!()
}
""",
        solution=r"""
use tokio::sync::{mpsc, oneshot};

pub enum ManagerCommand {
    Increment { by: i64, reply: oneshot::Sender<i64> },
    Get { reply: oneshot::Sender<i64> },
}

pub async fn run_manager(mut rx: mpsc::Receiver<ManagerCommand>) -> i64 {
    let mut count = 0i64;
    while let Some(command) = rx.recv().await {
        match command {
            ManagerCommand::Increment { by, reply } => {
                count += by;
                let _ = reply.send(count);
            }
            ManagerCommand::Get { reply } => {
                let _ = reply.send(count);
            }
        }
    }
    count
}
""",
        wrong=r"""
use tokio::sync::{mpsc, oneshot};

pub enum ManagerCommand {
    Increment { by: i64, reply: oneshot::Sender<i64> },
    Get { reply: oneshot::Sender<i64> },
}

pub async fn run_manager(mut rx: mpsc::Receiver<ManagerCommand>) -> i64 {
    let mut count = 0i64;
    while let Some(command) = rx.recv().await {
        match command {
            ManagerCommand::Increment { by, reply } => {
                // Wrong: overwrites the state instead of accumulating it.
                count = by;
                let _ = reply.send(count);
            }
            ManagerCommand::Get { reply } => {
                let _ = reply.send(count);
            }
        }
    }
    count
}
""",
        test=r"""
use exercise::{run_manager, ManagerCommand};
use tokio::sync::{mpsc, oneshot};

async fn increment(tx: &mpsc::Sender<ManagerCommand>, by: i64) -> i64 {
    let (reply, rx) = oneshot::channel();
    tx.send(ManagerCommand::Increment { by, reply }).await.unwrap();
    rx.await.unwrap()
}

async fn get(tx: &mpsc::Sender<ManagerCommand>) -> i64 {
    let (reply, rx) = oneshot::channel();
    tx.send(ManagerCommand::Get { reply }).await.unwrap();
    rx.await.unwrap()
}

#[tokio::test]
async fn increments_accumulate() {
    let (tx, rx) = mpsc::channel(4);
    let manager = tokio::spawn(run_manager(rx));
    assert_eq!(increment(&tx, 1).await, 1);
    assert_eq!(increment(&tx, 2).await, 3);
    assert_eq!(increment(&tx, 3).await, 6);
    assert_eq!(get(&tx).await, 6);
    drop(tx);
    assert_eq!(manager.await.unwrap(), 6);
}

#[tokio::test]
async fn negative_increments() {
    let (tx, rx) = mpsc::channel(4);
    let manager = tokio::spawn(run_manager(rx));
    assert_eq!(increment(&tx, -5).await, -5);
    assert_eq!(increment(&tx, 2).await, -3);
    assert_eq!(get(&tx).await, -3);
    drop(tx);
    assert_eq!(manager.await.unwrap(), -3);
}

#[tokio::test]
async fn dropped_reply_is_ignored() {
    let (tx, rx) = mpsc::channel(4);
    let manager = tokio::spawn(run_manager(rx));

    let (reply, reply_rx) = oneshot::channel();
    drop(reply_rx); // client no longer wants the answer
    tx.send(ManagerCommand::Increment { by: 5, reply }).await.unwrap();

    // The increment must still have happened even though the reply failed.
    assert_eq!(get(&tx).await, 5);
    drop(tx);
    assert_eq!(manager.await.unwrap(), 5);
}

#[tokio::test]
async fn no_commands() {
    let (tx, rx) = mpsc::channel::<ManagerCommand>(1);
    let manager = tokio::spawn(run_manager(rx));
    drop(tx);
    assert_eq!(manager.await.unwrap(), 0);
}
""",
        hints=[
            "count를 run_manager 지역 변수로 두고 명령을 처리할 때마다 갱신한다. reply.send는 Result를 반환하므로 실패해도 let _ =로 무시한다.",
            "while let Some(command) = rx.recv().await { match command { Increment { by, reply } => { count += by; let _ = reply.send(count); } Get { reply } => { let _ = reply.send(count); } } } 루프 후 count 반환.",
            "1) count = 0 2) recv 루프 3) Increment: count += by, reply.send(count) 4) Get: reply.send(count) 5) 루프 종료 후 count 반환.",
        ],
        learned="상태를 소유한 manager 태스크가 명령을 순서대로 처리하므로 외부 동기화가 필요 없고, 응답 채널 실패를 무시하면 클라이언트 이탈에도 강건해진다는 것을 익혔다.",
        why="모든 Increment가 같은 manager 태스크 안에서 count += by로 누적된다. 클라이언트가 응답 Receiver를 drop해도 reply.send는 Err를 반환할 뿐이며 let _ =가 이를 무시하므로 상태 변경은 유지된다. tx가 drop되면 rx.recv가 None을 주고 루프가 끝나 count가 반환된다.",
        compiler="ManagerCommand는 oneshot::Sender를 포함하지만 Send다. mpsc 채널과 oneshot 채널의 타입이 메시지 프로토콜을 컴파일 타임에 강제한다.",
        runtime="manager는 명령이 없으면 recv().await에서 대기한다. 각 명령은 즉시 처리되므로 응답 순서는 요청 순서와 같다.",
        mistakes=["reply.send의 Err를 unwrap해 클라이언트 이탈 시 manager가 panic하는 경우", "count를 덮어써 누적하지 않는 경우", "tx를 drop하지 않아 manager가 끝나지 않는 경우"],
        real_world="포지션/리스크 관리 태스크, 세션 매니저, 레이트 리미터처럼 단일 소유 상태를 순차적으로 갱신하는 컴포넌트에 적합하다. Chapter 13의 OMS도 같은 구조를 확장한다.",
    ),
    ex(
        id="064", slug="broadcast", title="broadcast", difficulty="Intermediate", kind="Implementation", time_minutes=8,
        objective="broadcast 채널로 하나의 값 스트림을 여러 구독자에게 복사해 전달한다.",
        theory="broadcast::channel(capacity)는 Sender와 초기 Receiver를 만든다. Sender::subscribe()로 구독자를 추가할 수 있고, send(value)는 모든 구독자에게 값을 복사해 전달한다. 느린 구독자가 capacity를 초과해 뒤처지면 RecvError::Lagged(n)이 발생하며 n개의 오래된 메시지를 건너뛴다. 모든 Sender가 drop되면 RecvError::Closed가 발생한다. 여기서는 capacity를 충분히 크게 주어 모든 구독자가 모든 값을 받는지 확인한다.",
        apis=["tokio::sync::broadcast", "Sender::subscribe", "broadcast::Receiver::recv", "RecvError::Closed"],
        requirements=["capacity가 0이면 1로 간주하시오.", "subscribers명의 구독자를 만들고 각자 태스크에서 sender가 닫힐 때까지 받은 값을 순서대로 Vec<i32>로 모으시오.", "values를 순서대로 broadcast하고 Sender를 drop한 뒤 모든 구독자 결과를 반환하시오.", "subscribers가 0이면 Ok(vec![])를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["broadcast 채널과 subscribe를 사용해 구독자 수만큼 태스크를 만드는지 확인한다."],
        tests=["all_subscribers_receive_all_values", "single_subscriber", "zero_subscribers_or_values"],
        stub="""
use tokio::sync::broadcast;

pub async fn broadcast_values(
    values: Vec<i32>,
    subscribers: usize,
    capacity: usize,
) -> Result<Vec<Vec<i32>>, String> {
    todo!()
}
""",
        solution=r"""
use tokio::sync::broadcast;

pub async fn broadcast_values(
    values: Vec<i32>,
    subscribers: usize,
    capacity: usize,
) -> Result<Vec<Vec<i32>>, String> {
    if subscribers == 0 {
        return Ok(Vec::new());
    }
    let capacity = capacity.max(1);
    let (tx, _initial_rx) = broadcast::channel::<i32>(capacity);
    let mut handles = Vec::with_capacity(subscribers);
    for _ in 0..subscribers {
        let mut rx = tx.subscribe();
        handles.push(tokio::spawn(async move {
            let mut received = Vec::new();
            loop {
                match rx.recv().await {
                    Ok(value) => received.push(value),
                    Err(broadcast::error::RecvError::Lagged(skipped)) => {
                        return Err(format!("subscriber lagged by {skipped} messages"));
                    }
                    Err(broadcast::error::RecvError::Closed) => break,
                }
            }
            Ok::<Vec<i32>, String>(received)
        }));
    }

    for value in values {
        tx.send(value).map_err(|e| format!("broadcast send failed: {e}"))?;
    }
    drop(tx);

    let mut results = Vec::with_capacity(subscribers);
    for handle in handles {
        results.push(handle.await.map_err(|e| format!("subscriber task panicked: {e}"))??);
    }
    Ok(results)
}
""",
        wrong=r"""
use tokio::sync::broadcast;

pub async fn broadcast_values(
    values: Vec<i32>,
    subscribers: usize,
    capacity: usize,
) -> Result<Vec<Vec<i32>>, String> {
    // Wrong: silently caps the number of subscribers at 2.
    if subscribers == 0 {
        return Ok(Vec::new());
    }
    let count = subscribers.min(2);
    let capacity = capacity.max(1);
    let (tx, _initial_rx) = broadcast::channel::<i32>(capacity);
    let mut handles = Vec::with_capacity(count);
    for _ in 0..count {
        let mut rx = tx.subscribe();
        handles.push(tokio::spawn(async move {
            let mut received = Vec::new();
            loop {
                match rx.recv().await {
                    Ok(value) => received.push(value),
                    Err(broadcast::error::RecvError::Lagged(_)) => break,
                    Err(broadcast::error::RecvError::Closed) => break,
                }
            }
            received
        }));
    }
    for value in values {
        let _ = tx.send(value);
    }
    drop(tx);
    let mut results = Vec::new();
    for handle in handles {
        results.push(handle.await.map_err(|e| e.to_string())?);
    }
    Ok(results)
}
""",
        test=r"""
use exercise::broadcast_values;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn all_subscribers_receive_all_values() {
    let result = tokio::time::timeout(
        Duration::from_secs(5),
        broadcast_values(vec![10, 20, 30], 3, 16),
    )
    .await
    .expect("broadcast timed out")
    .unwrap();
    assert_eq!(result, vec![vec![10, 20, 30]; 3]);
}

#[tokio::test(start_paused = true)]
async fn single_subscriber() {
    let result = tokio::time::timeout(
        Duration::from_secs(5),
        broadcast_values(vec![-1, 0, 1], 1, 4),
    )
    .await
    .expect("broadcast timed out")
    .unwrap();
    assert_eq!(result, vec![vec![-1, 0, 1]]);
}

#[tokio::test(start_paused = true)]
async fn zero_subscribers_or_values() {
    let none = tokio::time::timeout(Duration::from_secs(5), broadcast_values(vec![1, 2], 0, 4))
        .await
        .expect("broadcast timed out")
        .unwrap();
    assert!(none.is_empty());

    let empty = tokio::time::timeout(Duration::from_secs(5), broadcast_values(vec![], 3, 4))
        .await
        .expect("broadcast timed out")
        .unwrap();
    assert_eq!(empty, vec![vec![], vec![], vec![]]);
}
""",
        hints=[
            "broadcast::channel(capacity)로 Sender를 만들고, tx.subscribe()로 구독자별 Receiver를 얻는다. 각 구독자는 별도 태스크에서 Closed가 나올 때까지 recv한다.",
            "구독자 태스크를 모두 만든 뒤 tx.send(value)를 values 순서대로 호출하고 drop(tx)한다. 각 태스크는 Result<Vec<i32>, String>을 반환하게 하고 handles를 await해 모은다.",
            "1) subscribers==0이면 Ok(vec![]) 2) (tx, _) = broadcast::channel(cap) 3) subscribe() 후 태스크 spawn, Closed까지 recv 4) values send 5) drop(tx) 6) handles await해 결과 수집.",
        ],
        learned="broadcast가 하나의 Sender에서 모든 구독자에게 값을 복사해 전달하고, Sender drop 시 Closed로 구독자들이 종료된다는 것을 익혔다.",
        why="capacity가 16이고 값이 3개이므로 구독자들이 아직 recv하지 않아도 버퍼에 모두 들어가고, 구독자 태스크가 실행될 때 순서대로 꺼낸다. tx가 drop되면 버퍼를 다 비운 뒤 Closed가 되어 루프가 끝난다. 각 구독자는 독립적인 복사본을 받는다.",
        compiler="broadcast::Receiver<i32>는 Clone이 아니라서 각 태스크에 move로 넘긴다. 태스크 반환 타입을 Ok::<Vec<i32>, String>(received)처럼 명시해 에러 타입 추론을 돕는다.",
        runtime="broadcast 버퍼는 링 버퍼다. 느린 구독자가 capacity 이상 뒤처지면 Lagged(n)을 받고 오래된 메시지를 잃는다. 값이 작으면 각 구독자에게 O(구독자 수) 복사가 일어난다.",
        mistakes=["초기 Receiver를 사용하지 않으면서 구독자 수를 셀 때 혼동하는 경우", "capacity가 작아 느린 구독자가 Lagged를 받는 경우", "subscribe()를 send 이후에 호출해 이전 값을 못 받는 경우"],
        real_world="시세(quotes)를 전략 태스크, 리스크 태스크, 기록 태스크 등 여러 구독자에게 fan-out할 때 broadcast가 기본이다. 느린 구독자를 어떻게 처리할지(Lagged 무시, 연결 끊기, snapshot 재요청)는 시스템 정책에 따라 정한다. Chapter 13의 Market Data Distribution에서 이 패턴을 사용한다.",
    ),
    ex(
        id="065", slug="watch", title="watch", difficulty="Intermediate", kind="Implementation", time_minutes=8,
        objective="watch 채널로 마지막 값 하나만 유지하고, 구독자들이 Sender가 닫힌 뒤 최신 값을 읽게 한다.",
        theory="watch::channel(initial)은 마지막 값 하나만 보관한다. Sender::send(value)는 그 값을 교체하고 구독자에게 변경 알림을 보낸다. 구독자는 changed().await로 변경을 기다리고 borrow()로 최신 값을 읽는다. 중간 값을 모두 전달하는 broadcast와 달리, 구독자가 느리면 중간 값은 건너뛰고 항상 최신 값만 본다. Sender가 drop되면 changed()는 Err를 반환하지만 마지막 값은 borrow()로 읽을 수 있다.",
        apis=["tokio::sync::watch", "Sender::subscribe", "Receiver::changed", "Receiver::borrow"],
        requirements=["initial 값으로 watch 채널을 만드시오.", "readers명의 구독자 태스크를 spawn해 changed()가 Err를 반환할 때까지 기다리게 하시오.", "updates를 순서대로 send하고 Sender를 drop하시오.", "각 구독자가 종료 시점에 본 최신 값을 readers개 담은 Vec<i32>로 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["watch 채널을 사용해 각 구독자가 changed 루프 뒤 borrow한 최신 값을 반환하는지 확인한다."],
        tests=["readers_observe_latest_value", "no_updates_keep_initial", "zero_readers_and_single_update"],
        stub="""
use tokio::sync::watch;

pub async fn watch_latest(
    updates: Vec<i32>,
    initial: i32,
    readers: usize,
) -> Result<Vec<i32>, String> {
    todo!()
}
""",
        solution=r"""
use tokio::sync::watch;

pub async fn watch_latest(
    updates: Vec<i32>,
    initial: i32,
    readers: usize,
) -> Result<Vec<i32>, String> {
    let (tx, _initial_rx) = watch::channel(initial);
    let mut handles = Vec::with_capacity(readers);
    for _ in 0..readers {
        let mut rx = tx.subscribe();
        handles.push(tokio::spawn(async move {
            // Wait until the sender is dropped; intermediate values may be skipped.
            while rx.changed().await.is_ok() {}
            *rx.borrow()
        }));
    }

    for value in updates {
        tx.send(value)
            .map_err(|e| format!("watch send failed: {e}"))?;
    }
    drop(tx);

    let mut results = Vec::with_capacity(readers);
    for handle in handles {
        results.push(handle.await.map_err(|e| format!("reader task panicked: {e}"))?);
    }
    Ok(results)
}
""",
        wrong=r"""
use tokio::sync::watch;

pub async fn watch_latest(
    updates: Vec<i32>,
    initial: i32,
    readers: usize,
) -> Result<Vec<i32>, String> {
    // Wrong: returns the initial value instead of the latest value.
    let (tx, _initial_rx) = watch::channel(initial);
    for value in updates {
        tx.send(value).map_err(|e| e.to_string())?;
    }
    drop(tx);
    Ok(vec![initial; readers])
}
""",
        test=r"""
use exercise::watch_latest;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn readers_observe_latest_value() {
    let result = tokio::time::timeout(
        Duration::from_secs(5),
        watch_latest(vec![1, 2, 3], 0, 3),
    )
    .await
    .expect("watch timed out")
    .unwrap();
    assert_eq!(result, vec![3, 3, 3]);
}

#[tokio::test(start_paused = true)]
async fn no_updates_keep_initial() {
    let result = tokio::time::timeout(Duration::from_secs(5), watch_latest(vec![], 7, 2))
        .await
        .expect("watch timed out")
        .unwrap();
    assert_eq!(result, vec![7, 7]);
}

#[tokio::test(start_paused = true)]
async fn zero_readers_and_single_update() {
    let none = tokio::time::timeout(Duration::from_secs(5), watch_latest(vec![1], 0, 0))
        .await
        .expect("watch timed out")
        .unwrap();
    assert!(none.is_empty());

    let one = tokio::time::timeout(Duration::from_secs(5), watch_latest(vec![-5], 9, 1))
        .await
        .expect("watch timed out")
        .unwrap();
    assert_eq!(one, vec![-5]);
}
""",
        hints=[
            "watch::channel(initial)을 만들고 tx.subscribe()로 구독자 Receiver를 얻는다. 각 구독자는 while rx.changed().await.is_ok() {}로 Sender가 닫힐 때까지 기다린 뒤 *rx.borrow()를 반환한다.",
            "구독자 태스크를 모두 만든 뒤 updates를 tx.send로 보내고 drop(tx)한다. 그러면 changed()가 Err를 반환하며 각 태스크가 최신 값을 읽어 종료한다. handles를 await해 결과를 모은다.",
            "1) (tx, _) = watch::channel(initial) 2) readers번 subscribe 후 spawn: changed().await가 Err일 때까지 대기, *borrow() 반환 3) updates send 4) drop(tx) 5) handles await해 Vec 반환.",
        ],
        learned="watch가 중간 값을 버리고 최신 값만 유지하며, changed()의 Err(채널 종료) 이후에도 borrow()로 마지막 값을 읽을 수 있다는 것을 익혔다.",
        why="watch Sender는 최신 값 하나만 보관한다. send가 여러 번 호출되어도 구독자는 깨어날 때 최신 값만 본다. tx가 drop되면 changed()가 Err를 반환해 루프가 끝나고, 그 시점의 borrow()가 마지막으로 보낸 값을 반환한다.",
        compiler="watch::Receiver::borrow는 Ref<'_, T>를 반환하므로 *rx.borrow()로 값을 복사한다. T가 Copy이면 간단히 복사할 수 있다. 여러 구독자가 각자 Receiver를 소유한다.",
        runtime="watch는 구독자에게 '값이 바뀌었다'는 알림만 보내고 값 자체는 공유 상태에서 읽는다. 느린 구독자는 중간 값을 자연스럽게 건너뛴다.",
        mistakes=["모든 중간 값이 전달된다고 기대하는 경우(broadcast와 혼동)", "changed()의 Err를 panic으로 처리해 Sender drop 시 실패하는 경우", "borrow()로 얻은 Ref를 오래 들고 있어 Sender의 send를 막는 경우"],
        real_world="최신 설정/리스크 한도/연결 상태/마지막 체결가처럼 '가장 최근 값'만 중요하고 모든 이력은 필요 없는 상태 공유에 watch가 적합하다.",
    ),
    ex(
        id="066", slug="channel_selection", title="Channel Selection", difficulty="Intermediate", kind="Implementation", time_minutes=10,
        objective="tokio::select!로 두 mpsc Receiver를 동시에 기다리며 어느 쪽이 닫혀도 나머지를 끝까지 소비한다.",
        theory="tokio::select!는 여러 async 표현식 중 먼저 완료되는 하나를 기다린다. 각 branch에 if 조건을 붙여 비활성화할 수 있다. 두 채널을 하나의 루프에서 처리할 때는 각 채널이 닫혔다는 상태(open_a, open_b)를 따로 관리해야 한다. 한 채널이 닫혔다고 루프를 빠져나오면 다른 채널의 남은 메시지를 잃는다. 도착 순서는 스케줄링에 따라 달라질 수 있으므로 테스트는 정렬로 비교한다.",
        apis=["tokio::select!", "mpsc::Receiver::recv", "branch guard `if open`", "multi-channel merge"],
        requirements=["capacity 4인 두 mpsc 채널 a, b를 만들고 각 입력 Vec을 보내는 생산자 태스크를 spawn하시오.", "select!로 두 Receiver를 모두 감시하되, A에서 받은 v는 v*10, B에서 받은 v는 v*100으로 변환해 결과 Vec에 넣으시오.", "한 채널이 None으로 닫혀도 다른 채널은 계속 소비하고, 둘 다 닫히면 종료하시오.", "생산자 태스크들을 await한 뒤 모은 결과를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "결과 순서는 보장하지 않는다(테스트가 정렬)."],
        manual_review=["select! branch guard로 닫힌 채널을 비활성화하고 두 채널이 모두 닫힐 때까지 루프를 유지하는지 확인한다."],
        tests=["merges_both_channels", "handles_empty_channels", "keeps_channel_tags"],
        stub="""
use tokio::sync::mpsc;

pub async fn select_merge(a: Vec<i32>, b: Vec<i32>) -> Vec<i32> {
    todo!()
}
""",
        solution=r"""
use tokio::sync::mpsc;

pub async fn select_merge(a: Vec<i32>, b: Vec<i32>) -> Vec<i32> {
    let (tx_a, mut rx_a) = mpsc::channel::<i32>(4);
    let (tx_b, mut rx_b) = mpsc::channel::<i32>(4);

    let producer_a = tokio::spawn(async move {
        for value in a {
            if tx_a.send(value).await.is_err() {
                break;
            }
        }
    });
    let producer_b = tokio::spawn(async move {
        for value in b {
            if tx_b.send(value).await.is_err() {
                break;
            }
        }
    });

    let mut out = Vec::new();
    let mut open_a = true;
    let mut open_b = true;
    while open_a || open_b {
        tokio::select! {
            msg = rx_a.recv(), if open_a => {
                match msg {
                    Some(value) => out.push(value * 10),
                    None => open_a = false,
                }
            }
            msg = rx_b.recv(), if open_b => {
                match msg {
                    Some(value) => out.push(value * 100),
                    None => open_b = false,
                }
            }
        }
    }
    producer_a.await.expect("producer A panicked");
    producer_b.await.expect("producer B panicked");
    out
}
""",
        wrong=r"""
use tokio::sync::mpsc;

pub async fn select_merge(a: Vec<i32>, _b: Vec<i32>) -> Vec<i32> {
    // Wrong: drains channel A only; channel B's values are never collected.
    let (tx_a, mut rx_a) = mpsc::channel::<i32>(4);
    let (tx_b, _rx_b) = mpsc::channel::<i32>(4);
    let producer_a = tokio::spawn(async move {
        for value in a {
            let _ = tx_a.send(value).await;
        }
    });
    drop(tx_b);
    let mut out = Vec::new();
    while let Some(value) = rx_a.recv().await {
        out.push(value * 10);
    }
    producer_a.await.unwrap();
    out
}
""",
        test=r"""
use exercise::select_merge;
use std::time::Duration;

fn sorted(mut values: Vec<i32>) -> Vec<i32> {
    values.sort_unstable();
    values
}

#[tokio::test(start_paused = true)]
async fn merges_both_channels() {
    let result = tokio::time::timeout(Duration::from_secs(5), select_merge(vec![1, 2, 3], vec![4, 5]))
        .await
        .expect("select_merge timed out");
    assert_eq!(sorted(result), vec![10, 20, 30, 400, 500]);
}

#[tokio::test(start_paused = true)]
async fn handles_empty_channels() {
    let only_b = tokio::time::timeout(Duration::from_secs(5), select_merge(vec![], vec![7, 8]))
        .await
        .expect("select_merge timed out");
    assert_eq!(sorted(only_b), vec![700, 800]);

    let both_empty = tokio::time::timeout(Duration::from_secs(5), select_merge(vec![], vec![]))
        .await
        .expect("select_merge timed out");
    assert!(both_empty.is_empty());
}

#[tokio::test(start_paused = true)]
async fn keeps_channel_tags() {
    let result = tokio::time::timeout(Duration::from_secs(5), select_merge(vec![9], vec![]))
        .await
        .expect("select_merge timed out");
    assert_eq!(result, vec![90]);
}
""",
        hints=[
            "select!의 각 branch에 `if open_a` 같은 guard를 붙여 닫힌 채널을 비활성화한다. 두 채널이 모두 닫혀야 루프를 빠져나온다.",
            "while open_a || open_b { tokio::select! { msg = rx_a.recv(), if open_a => match msg { Some(v) => out.push(v*10), None => open_a = false }, msg = rx_b.recv(), if open_b => ... } } 두 생산자를 spawn해 두고, 끝나면 await한다.",
            "1) 두 channel(4)와 producer 두 개 spawn 2) open_a=open_b=true 3) while open_a || open_b에서 select! 4) Some이면 변환해 push, None이면 해당 flag false 5) producer 둘 await 6) out 반환.",
        ],
        learned="select!에서 여러 채널을 합칠 때는 채널별 종료 상태를 관리해야 하며, guard로 닫힌 branch를 비활성화해야 한다는 것을 익혔다.",
        why="두 Receiver 중 먼저 준비된 쪽이 선택되어 값을 push한다. A가 먼저 닫혀도 open_b가 true이므로 B branch가 계속 활성화되어 남은 값을 모두 받는다. 둘 다 false가 되면 루프가 끝난다. select!는 공정성을 위해 준비된 branch 중 무작위로 고르므로 결과 순서는 비결정적이다.",
        compiler="select! 매크로는 각 branch의 Future를 합성한다. guard `if open_a`는 컴파일 타임 조건이 아니라 매 poll마다 평가되는 런타임 조건이다.",
        runtime="select!는 매 반복에서 활성 branch들의 Future를 poll한다. 준비된 것이 없으면 모두 Pending이 되어 waker를 등록하고, 하나가 깨어나면 다시 poll한다. 한 branch가 완료되면 나머지 branch Future는 drop된다. recv()는 cancellation safe이므로 다음 반복에서 다시 호출해도 메시지를 잃지 않는다.",
        mistakes=["한 채널이 닫혔을 때 루프 전체를 종료해 다른 채널을 버리는 경우", "guard 없이 닫힌 Receiver를 계속 poll해 None으로 busy loop를 도는 경우", "select!의 도착 순서를 특정 순서로 가정하는 경우"],
        real_world="여러 입력 소스(시세 피드, 주문 응답, 타이머, 종료 신호)를 하나의 이벤트 루프에서 처리하는 것이 서버/거래 시스템의 핵심 패턴이다. Chapter 09와 13에서 select!를 더 깊게 사용한다.",
    ),
    ex(
        id="067", slug="actor_kv_store", title="Actor-style Key-Value Store", difficulty="Advanced", kind="Mini Project", time_minutes=18,
        objective="ActorHandle과 내부 actor 태스크를 구현해 mpsc 명령 + oneshot 응답으로 KV 저장소를 캡슐화한다.",
        theory="액터(actor)는 상태를 소유한 태스크와 그 상태에 접근하는 핸들로 구성된다. ActorHandle은 mpsc::Sender<ActorCommand>와 actor의 JoinHandle을 소유하고, 공개 메서드 set/get/delete/len은 명령을 보내고 oneshot 응답을 기다린다. shutdown(self)는 Sender를 drop해 actor가 자연스럽게 종료되게 한 뒤 JoinHandle을 await한다. 이 구조에서는 HashMap을 외부에 노출하지 않으므로 Mutex나 RwLock이 전혀 필요 없다.",
        apis=["mpsc::channel", "oneshot::channel", "ActorHandle", "shutdown(self)", "JoinHandle::await"],
        requirements=["ActorHandle::spawn은 capacity 16인 명령 채널과 actor 태스크(run_actor)를 만들고 핸들을 반환하시오.", "set은 Set 명령을 보내고 완료를 기다리시오.", "get/delete/len은 대응하는 명령을 보내고 oneshot 응답을 Result로 반환하시오.", "run_actor는 Set/Get/Delete/Len 명령을 처리하며, 채널이 닫히면 종료하시오.", "shutdown(self)는 Sender를 drop하고 actor 태스크가 끝날 때까지 기다리시오."],
        constraints=["공개 타입/메서드 시그니처를 변경하지 마시오.", "저장소를 Arc<Mutex<...>>나 Arc<RwLock<...>>로 공유하지 말고 actor 태스크 내부에만 두시오."],
        manual_review=["HashMap이 run_actor 지역 변수로만 존재하는지 확인한다. 채널 종료 후 JoinHandle을 await하는 shutdown인지 확인한다."],
        tests=["actor_operations", "handles_empty_key_and_value", "many_keys_and_deletes"],
        stub="""
use tokio::sync::{mpsc, oneshot};

pub enum ActorCommand {
    Set { key: String, value: String },
    Get { key: String, reply: oneshot::Sender<Option<String>> },
    Delete { key: String, reply: oneshot::Sender<bool> },
    Len { reply: oneshot::Sender<usize> },
}

pub struct ActorHandle {
    tx: mpsc::Sender<ActorCommand>,
    join: tokio::task::JoinHandle<()>,
}

impl ActorHandle {
    pub fn spawn() -> Self {
        todo!()
    }

    pub async fn set(&self, key: &str, value: &str) -> Result<(), &'static str> {
        let _ = (key, value);
        todo!()
    }

    pub async fn get(&self, key: &str) -> Result<Option<String>, &'static str> {
        let _ = key;
        todo!()
    }

    pub async fn delete(&self, key: &str) -> Result<bool, &'static str> {
        let _ = key;
        todo!()
    }

    pub async fn len(&self) -> Result<usize, &'static str> {
        todo!()
    }

    pub async fn shutdown(self) -> Result<(), &'static str> {
        todo!()
    }
}

pub async fn run_actor(mut rx: mpsc::Receiver<ActorCommand>) {
    todo!()
}
""",
        solution=r"""
use std::collections::HashMap;
use tokio::sync::{mpsc, oneshot};

pub enum ActorCommand {
    Set { key: String, value: String },
    Get { key: String, reply: oneshot::Sender<Option<String>> },
    Delete { key: String, reply: oneshot::Sender<bool> },
    Len { reply: oneshot::Sender<usize> },
}

pub struct ActorHandle {
    tx: mpsc::Sender<ActorCommand>,
    join: tokio::task::JoinHandle<()>,
}

impl ActorHandle {
    pub fn spawn() -> Self {
        let (tx, rx) = mpsc::channel(16);
        let join = tokio::spawn(run_actor(rx));
        Self { tx, join }
    }

    pub async fn set(&self, key: &str, value: &str) -> Result<(), &'static str> {
        self.tx
            .send(ActorCommand::Set {
                key: key.to_string(),
                value: value.to_string(),
            })
            .await
            .map_err(|_| "actor stopped")
    }

    pub async fn get(&self, key: &str) -> Result<Option<String>, &'static str> {
        let (reply, reply_rx) = oneshot::channel();
        self.tx
            .send(ActorCommand::Get {
                key: key.to_string(),
                reply,
            })
            .await
            .map_err(|_| "actor stopped")?;
        reply_rx.await.map_err(|_| "actor dropped reply")
    }

    pub async fn delete(&self, key: &str) -> Result<bool, &'static str> {
        let (reply, reply_rx) = oneshot::channel();
        self.tx
            .send(ActorCommand::Delete {
                key: key.to_string(),
                reply,
            })
            .await
            .map_err(|_| "actor stopped")?;
        reply_rx.await.map_err(|_| "actor dropped reply")
    }

    pub async fn len(&self) -> Result<usize, &'static str> {
        let (reply, reply_rx) = oneshot::channel();
        self.tx
            .send(ActorCommand::Len { reply })
            .await
            .map_err(|_| "actor stopped")?;
        reply_rx.await.map_err(|_| "actor dropped reply")
    }

    pub async fn shutdown(self) -> Result<(), &'static str> {
        let ActorHandle { tx, join } = self;
        drop(tx);
        join.await.map_err(|_| "actor panicked")
    }
}

pub async fn run_actor(mut rx: mpsc::Receiver<ActorCommand>) {
    let mut store: HashMap<String, String> = HashMap::new();
    while let Some(command) = rx.recv().await {
        match command {
            ActorCommand::Set { key, value } => {
                store.insert(key, value);
            }
            ActorCommand::Get { key, reply } => {
                let _ = reply.send(store.get(&key).cloned());
            }
            ActorCommand::Delete { key, reply } => {
                let _ = reply.send(store.remove(&key).is_some());
            }
            ActorCommand::Len { reply } => {
                let _ = reply.send(store.len());
            }
        }
    }
}
""",
        wrong=r"""
use std::collections::HashMap;
use tokio::sync::{mpsc, oneshot};

pub enum ActorCommand {
    Set { key: String, value: String },
    Get { key: String, reply: oneshot::Sender<Option<String>> },
    Delete { key: String, reply: oneshot::Sender<bool> },
    Len { reply: oneshot::Sender<usize> },
}

pub struct ActorHandle {
    tx: mpsc::Sender<ActorCommand>,
    join: tokio::task::JoinHandle<()>,
}

impl ActorHandle {
    pub fn spawn() -> Self {
        let (tx, rx) = mpsc::channel(16);
        let join = tokio::spawn(run_actor(rx));
        Self { tx, join }
    }

    pub async fn set(&self, key: &str, value: &str) -> Result<(), &'static str> {
        self.tx
            .send(ActorCommand::Set { key: key.to_string(), value: value.to_string() })
            .await
            .map_err(|_| "actor stopped")
    }

    pub async fn get(&self, key: &str) -> Result<Option<String>, &'static str> {
        let (reply, reply_rx) = oneshot::channel();
        self.tx
            .send(ActorCommand::Get { key: key.to_string(), reply })
            .await
            .map_err(|_| "actor stopped")?;
        reply_rx.await.map_err(|_| "actor dropped reply")
    }

    pub async fn delete(&self, key: &str) -> Result<bool, &'static str> {
        let (reply, reply_rx) = oneshot::channel();
        self.tx
            .send(ActorCommand::Delete { key: key.to_string(), reply })
            .await
            .map_err(|_| "actor stopped")?;
        reply_rx.await.map_err(|_| "actor dropped reply")
    }

    pub async fn len(&self) -> Result<usize, &'static str> {
        let (reply, reply_rx) = oneshot::channel();
        self.tx
            .send(ActorCommand::Len { reply })
            .await
            .map_err(|_| "actor stopped")?;
        reply_rx.await.map_err(|_| "actor dropped reply")
    }

    pub async fn shutdown(self) -> Result<(), &'static str> {
        let ActorHandle { tx, join } = self;
        drop(tx);
        join.await.map_err(|_| "actor panicked")
    }
}

pub async fn run_actor(mut rx: mpsc::Receiver<ActorCommand>) {
    let mut store: HashMap<String, String> = HashMap::new();
    while let Some(command) = rx.recv().await {
        match command {
            ActorCommand::Set { key, value } => {
                store.insert(key, value);
            }
            ActorCommand::Get { key, reply } => {
                let _ = reply.send(store.get(&key).cloned());
            }
            // Wrong: removes nothing and always replies false.
            ActorCommand::Delete { key: _, reply } => {
                let _ = reply.send(false);
            }
            ActorCommand::Len { reply } => {
                let _ = reply.send(store.len());
            }
        }
    }
}
""",
        test=r"""
use exercise::ActorHandle;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn actor_operations() {
    tokio::time::timeout(Duration::from_secs(5), async {
        let actor = ActorHandle::spawn();
        assert_eq!(actor.len().await.unwrap(), 0);
        assert_eq!(actor.get("a").await.unwrap(), None);

        actor.set("a", "1").await.unwrap();
        actor.set("b", "2").await.unwrap();
        assert_eq!(actor.get("a").await.unwrap().as_deref(), Some("1"));
        assert_eq!(actor.len().await.unwrap(), 2);

        actor.set("a", "10").await.unwrap();
        assert_eq!(actor.get("a").await.unwrap().as_deref(), Some("10"));

        assert!(actor.delete("a").await.unwrap());
        assert!(!actor.delete("a").await.unwrap());
        assert_eq!(actor.get("a").await.unwrap(), None);
        assert_eq!(actor.len().await.unwrap(), 1);
        assert_eq!(actor.get("b").await.unwrap().as_deref(), Some("2"));

        actor.shutdown().await.unwrap();
    })
    .await
    .expect("actor test timed out");
}

#[tokio::test(start_paused = true)]
async fn handles_empty_key_and_value() {
    tokio::time::timeout(Duration::from_secs(5), async {
        let actor = ActorHandle::spawn();
        actor.set("", "").await.unwrap();
        actor.set("k", "").await.unwrap();
        assert_eq!(actor.get("").await.unwrap().as_deref(), Some(""));
        assert_eq!(actor.get("k").await.unwrap().as_deref(), Some(""));
        assert_eq!(actor.len().await.unwrap(), 2);
        assert!(actor.delete("").await.unwrap());
        assert_eq!(actor.get("").await.unwrap(), None);
        actor.shutdown().await.unwrap();
    })
    .await
    .expect("actor test timed out");
}

#[tokio::test(start_paused = true)]
async fn many_keys_and_deletes() {
    tokio::time::timeout(Duration::from_secs(10), async {
        let actor = ActorHandle::spawn();
        for i in 0..30 {
            actor.set(&format!("k{i}"), &format!("v{i}")).await.unwrap();
        }
        assert_eq!(actor.len().await.unwrap(), 30);
        for i in (0..30).step_by(2) {
            assert!(actor.delete(&format!("k{i}")).await.unwrap());
        }
        assert_eq!(actor.len().await.unwrap(), 15);
        for i in 0..30 {
            let key = format!("k{i}");
            let expected = if i % 2 == 0 { None } else { Some(format!("v{i}")) };
            assert_eq!(actor.get(&key).await.unwrap(), expected, "key {key}");
        }
        actor.shutdown().await.unwrap();
    })
    .await
    .expect("actor test timed out");
}
""",
        hints=[
            "ActorHandle::spawn은 mpsc::channel(16)과 tokio::spawn(run_actor(rx))를 만들고 필드에 저장한다. 각 메서드는 명령을 send한 뒤 oneshot 응답을 await한다.",
            "run_actor는 지역 HashMap을 두고 while let Some(cmd) = rx.recv().await로 Set/Get/Delete/Len을 처리한다. shutdown은 let ActorHandle { tx, join } = self; drop(tx); join.await로 actor 종료를 기다린다.",
            "1) run_actor: HashMap + recv 루프 + match(Set/Get/Delete/Len, reply.send) 2) spawn: channel(16), spawn(run_actor(rx)) 3) set: tx.send(Set) 4) get/delete/len: oneshot 만들어 보내고 reply_rx.await 5) shutdown: tx drop 후 join.await.",
        ],
        learned="ActorHandle이 mpsc 명령 채널과 JoinHandle을 캡슐화하고, 상태 HashMap은 actor 태스크만 소유하는 actor 패턴을 완성했다.",
        why="모든 상태 변경은 run_actor 안에서 순서대로 실행된다. 핸들의 메서드는 명령을 보내고 oneshot 응답을 기다리므로 호출자에게는 비동기 API처럼 보인다. shutdown에서 Sender를 drop하면 recv가 None을 반환해 actor 루프가 끝나고 join이 완료된다. HashMap은 actor와 함께 drop되어 누수가 없다.",
        compiler="ActorHandle은 Sender와 JoinHandle을 소유하며 Send다. ActorCommand가 oneshot::Sender를 포함하므로 각 요청의 응답 타입이 컴파일 타임에 강제된다. shutdown(self)는 핸들을 소비해 종료 후 사용을 막는다.",
        runtime="actor는 명령이 없으면 recv().await에서 Pending으로 대기한다. 명령이 오면 즉시 처리하고 응답을 보낸다. 여러 태스크가 ActorHandle을 공유하려면 Arc<ActorHandle>로 감쌀 수 있지만 shutdown은 소유권이 필요하므로 마지막에 Arc::try_unwrap 등을 사용해야 한다.",
        mistakes=["HashMap을 Arc<Mutex<...>>로 밖에 두어 actor 패턴의 장점을 없애는 경우", "shutdown에서 tx를 drop하지 않아 join이 영원히 끝나지 않는 경우", "reply.send 실패를 panic으로 처리해 actor가 죽는 경우", "ActorHandle을 Clone하려다 JoinHandle 소유권 문제를 만나는 경우"],
        real_world="액터 모델은 주문 관리 시스템(OMS), 매칭 엔진, 세션 관리자, 게임 서버 룸처럼 상태를 단일 태스크가 소유하는 컴포넌트에 적합하다. Chapter 13은 이 패턴 위에 시세/전략/OMS/엔진을 조합한다.",
    ),
]
