from ._base import ex

CHAPTER = {
    "code": "07",
    "title": "MPSC Channels",
    "dir": "07_mpsc_channels",
    "summary": "mpsc Sender/Receiver, send/recv, clone, 종료, bounded channel, backpressure, pipeline",
    "intro": """
`tokio::sync::mpsc`는 다중 생산자, 단일 소비자(multi-producer, single-consumer) 비동기 채널이다. 생산자는 `Sender<T>`로 값을 보내고, 소비자는 `Receiver<T>`로 받는다. 모든 `Sender`가 drop되면 채널이 닫히고 `recv()`는 `None`을 반환한다.

`mpsc::channel(capacity)`는 bounded 채널이다. 버퍼가 가득 차면 `send().await`가 소비자가 공간을 만들 때까지 기다린다. 이 **backpressure**가 무한 메모리 증가를 막아 준다. `unbounded_channel()`은 capacity 제한이 없지만 생산자가 소비자보다 빠르면 메모리가 무한정 늘어날 수 있다. 이 챕터에서는 bounded 채널을 기본으로 사용하고, 채널 종료 조건과 backpressure를 실험으로 확인한다.
""",
    "goals": [
        "mpsc::channel로 Sender/Receiver를 만들고 send/recv로 값을 주고받는다.",
        "Sender를 clone해 여러 생산자가 하나의 Receiver로 보내게 한다.",
        "모든 Sender가 drop되어야 Receiver가 종료된다는 것을 이해한다.",
        "bounded channel이 가득 차면 send가 대기하는 backpressure를 관찰한다.",
        "bounded channel로 producer-consumer pipeline을 구성하고 각 단계에서 Sender를 적절히 drop한다.",
    ],
    "notes": "Sender를 어딘가에 남겨 두면 채널이 닫히지 않아 Receiver의 recv 루프가 끝나지 않는다. 테스트는 paused 런타임의 timeout을 사용해 이런 종료 실패를 빠르고 결정적으로 검출한다.",
    "docs": [
        ("tokio::sync::mpsc", "https://docs.rs/tokio/latest/tokio/sync/mpsc/index.html"),
        ("mpsc::channel", "https://docs.rs/tokio/latest/tokio/sync/mpsc/fn.channel.html"),
        ("Tokio Tutorial - Channels", "https://tokio.rs/tokio/tutorial/channels"),
    ],
}

EXERCISES = [
    ex(
        id="052", slug="sender_receiver", title="Sender와 Receiver", difficulty="Beginner", kind="Implementation", time_minutes=4,
        objective="mpsc 채널을 만들고 값을 보낸 뒤 받아 반환한다.",
        theory="mpsc::channel(capacity)는 (Sender<T>, Receiver<T>) 튜플을 반환한다. Sender::send(value).await는 값을 채널에 넣고, Receiver::recv().await는 Option<T>를 반환한다. 여기서는 capacity 1 채널에 value*2를 보내고 다시 받아 반환한다.",
        apis=["tokio::sync::mpsc::channel", "Sender::send", "Receiver::recv"],
        requirements=["capacity 1인 mpsc 채널을 만드시오.", "value * 2를 보낸 뒤 Receiver로 받아 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["mpsc 채널을 실제로 사용했는지 확인한다. value * 2를 바로 반환해도 동작 테스트는 통과한다."],
        tests=["doubles_value", "handles_negative_and_zero", "repeatable_calls"],
        stub="""
use tokio::sync::mpsc;

pub async fn roundtrip_value(value: i32) -> i32 {
    todo!()
}
""",
        solution=r"""
use tokio::sync::mpsc;

pub async fn roundtrip_value(value: i32) -> i32 {
    let (tx, mut rx) = mpsc::channel(1);
    tx.send(value * 2).await.expect("receiver dropped");
    rx.recv().await.expect("sender dropped")
}
""",
        wrong=r"""
use tokio::sync::mpsc;

pub async fn roundtrip_value(value: i32) -> i32 {
    // Wrong: creates a channel but returns the unmodified input.
    let (_tx, _rx) = mpsc::channel::<i32>(1);
    value
}
""",
        test=r"""
use exercise::roundtrip_value;

#[tokio::test]
async fn doubles_value() {
    assert_eq!(roundtrip_value(21).await, 42);
    assert_eq!(roundtrip_value(1).await, 2);
}

#[tokio::test]
async fn handles_negative_and_zero() {
    assert_eq!(roundtrip_value(0).await, 0);
    assert_eq!(roundtrip_value(-7).await, -14);
}

#[tokio::test]
async fn repeatable_calls() {
    for value in -5..=5 {
        assert_eq!(roundtrip_value(value).await, value * 2);
    }
}
""",
        hints=[
            "mpsc 채널은 (tx, rx) 튜플을 만든다. tx.send(...).await로 보내고 rx.recv().await로 받는다.",
            "let (tx, mut rx) = mpsc::channel(1); tx.send(value * 2).await.unwrap(); rx.recv().await.unwrap()를 반환한다.",
            "1) mpsc::channel(1) 2) send(value * 2).await 3) recv().await의 값 반환.",
        ],
        learned="mpsc::channel로 Sender와 Receiver를 만들고 send/recv로 값을 주고받는 기본 흐름을 익혔다.",
        why="send는 값의 소유권을 채널로 이동시키고, recv는 그 소유권을 Receiver 쪽으로 꺼낸다. capacity 1이므로 value*2 하나를 보내는 데는 대기가 필요 없다.",
        compiler="Sender<i32>와 Receiver<i32>는 value*2 리터럴을 통해 타입이 추론된다. recv()는 Option<i32>를 반환하므로 expect로 값을 꺼낸다.",
        runtime="send는 버퍼에 공간이 있으면 즉시 완료되고, recv는 값이 있으면 즉시 반환한다. 둘 다 필요하면 Pending이 되어 다른 태스크가 실행된다.",
        mistakes=["recv()의 Option을 벗기지 않고 i32로 쓰려는 경우", "capacity 0으로 channel을 만들려는 경우(panic)", "Receiver를 mut로 선언하지 않아 recv를 호출하지 못하는 경우"],
        real_world="액터(actor) 태스크에 명령을 보내는 가장 기본 채널이 mpsc다. Chapter 08에서는 여기에 oneshot 응답 채널을 붙여 request-response를 만든다.",
    ),
    ex(
        id="053", slug="send_recv", title="send와 recv", difficulty="Beginner", kind="Implementation", time_minutes=6,
        objective="생산자 태스크가 bounded 채널로 값을 보내고 소비자가 모두 받는 기본 파이프라인을 만든다.",
        theory="bounded 채널에서 생산자와 소비자가 같은 태스크에 있으면 capacity를 넘는 순간 send가 영원히 기다릴 수 있다. 그래서 생산자를 tokio::spawn으로 분리한다. 생산자가 모든 값을 보내고 Sender를 drop하면 Receiver는 남은 값을 모두 받은 뒤 None을 만난다.",
        apis=["mpsc::channel", "tokio::spawn", "Sender::send().await", "while let Some(v) = rx.recv().await"],
        requirements=["capacity 4인 채널을 만드시오.", "생산자 태스크에서 values의 각 v를 v*3으로 변환해 순서대로 보내시오.", "소비자는 채널이 닫힐 때까지 모든 값을 받아 Vec<i32>로 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["생산자와 소비자가 채널로 분리되어 있는지 확인한다. 생산자 태스크가 Sender를 drop해 채널을 닫아야 한다."],
        tests=["transforms_all_values", "handles_empty_input", "works_with_more_values_than_capacity"],
        stub="""
use tokio::sync::mpsc;

pub async fn pipeline(values: Vec<i32>) -> Vec<i32> {
    todo!()
}
""",
        solution=r"""
use tokio::sync::mpsc;

pub async fn pipeline(values: Vec<i32>) -> Vec<i32> {
    let (tx, mut rx) = mpsc::channel(4);
    let producer = tokio::spawn(async move {
        for value in values {
            if tx.send(value * 3).await.is_err() {
                break;
            }
        }
        // tx is dropped here, closing the channel.
    });
    let mut results = Vec::new();
    while let Some(value) = rx.recv().await {
        results.push(value);
    }
    producer.await.expect("producer task panicked");
    results
}
""",
        wrong=r"""
use tokio::sync::mpsc;

pub async fn pipeline(values: Vec<i32>) -> Vec<i32> {
    // Wrong: uses try_send without a consumer draining concurrently; values beyond
    // capacity are silently lost.
    let (tx, mut rx) = mpsc::channel(4);
    for value in values {
        if tx.try_send(value * 3).is_err() {
            break;
        }
    }
    let mut results = Vec::new();
    while let Ok(value) = rx.try_recv() {
        results.push(value);
    }
    results
}
""",
        test=r"""
use exercise::pipeline;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn transforms_all_values() {
    let values: Vec<i32> = (0..20).collect();
    let result = tokio::time::timeout(Duration::from_secs(5), pipeline(values.clone()))
        .await
        .expect("pipeline timed out");
    let expected: Vec<i32> = values.iter().map(|v| v * 3).collect();
    assert_eq!(result, expected);
}

#[tokio::test(start_paused = true)]
async fn handles_empty_input() {
    let result = tokio::time::timeout(Duration::from_secs(5), pipeline(vec![]))
        .await
        .expect("pipeline timed out");
    assert!(result.is_empty());
}

#[tokio::test(start_paused = true)]
async fn works_with_more_values_than_capacity() {
    let values: Vec<i32> = (1..=200).collect();
    let result = tokio::time::timeout(Duration::from_secs(5), pipeline(values.clone()))
        .await
        .expect("pipeline timed out");
    assert_eq!(result.len(), 200);
    assert_eq!(result[0], 3);
    assert_eq!(result[199], 600);
}
""",
        hints=[
            "capacity가 4인데 값이 20개라면 생산자와 소비자가 동시에 움직여야 한다. 생산자를 tokio::spawn으로 분리하고 소비자는 main에서 recv 루프를 돌린다.",
            "producer = tokio::spawn(async move { for v in values { tx.send(v*3).await...; } }); main은 while let Some(v) = rx.recv().await로 모은다. 생산자 태스크가 끝나면 tx가 drop되어 recv가 None을 반환한다.",
            "1) channel(4) 2) tx를 move한 producer spawn (v*3 전송) 3) while let Some으로 수집 4) producer.await 5) 결과 반환.",
        ],
        learned="bounded 채널에서는 생산자와 소비자가 동시에 진행해야 하며, 생산자의 Sender가 drop되면 소비자의 recv 루프가 자연스럽게 종료된다는 것을 익혔다.",
        why="생산자 태스크가 4개까지 버퍼를 채우면 send에서 Pending이 되고, 소비자가 recv로 공간을 만들면 다시 깨어난다. 생산자가 모든 값을 보내고 Sender를 drop하면 버퍼를 다 비운 뒤 recv가 None을 반환한다.",
        compiler="tx가 async move 블록으로 이동하므로 생산자 태스크가 끝나면 자동으로 drop된다. rx는 main에 남아 while let으로 Option<i32>를 처리한다.",
        runtime="send와 recv는 상대가 없으면 Pending이 되어 다른 태스크가 실행될 기회를 준다. capacity 4 덕분에 생산자는 소비자보다 훨씬 앞서 메모리를 무한정 쓰지 못한다.",
        mistakes=["for v in values { tx.send(...).await }를 main에서 먼저 실행해 capacity에서 deadlock이 나는 경우", "producer의 JoinHandle을 await하지 않아 panic을 놓치는 경우", "try_send로 바꿔 값이 조용히 버려지게 하는 경우"],
        real_world="시세 수신 태스크가 전략 태스크로 메시지를 보내는 기본 구조가 이 pipeline이다. bounded capacity로 생산 속도를 제한하고, Sender drop을 종료 신호로 사용한다.",
    ),
    ex(
        id="054", slug="multiple_producers", title="Multiple Producers", difficulty="Intermediate", kind="Implementation", time_minutes=7,
        objective="여러 생산자 태스크가 하나의 mpsc Receiver로 값을 보내게 하고, 원본 Sender를 drop해 종료를 보장한다.",
        theory="mpsc의 S는 multi-producer를 뜻한다. Sender::clone으로 만든 여러 핸들을 각 태스크에 넘기면 하나의 Receiver로 값이 모인다. 이때 원본 Sender까지 drop해야 한다는 점이 중요하다. 하나라도 살아 있으면 모든 생산자가 끝나도 recv 루프가 None을 받지 못한다. 값의 도착 순서는 스케줄링에 따라 달라질 수 있으므로 API에서 정렬해 결정적으로 만든다.",
        apis=["Sender::clone", "drop(tx)", "mpsc::channel", "tokio::spawn"],
        requirements=["inputs의 각 Vec마다 생산자 태스크를 spawn하시오.", "각 생산자는 입력 v를 v*10으로 변환해 공유 채널로 보내시오.", "원본 Sender를 drop한 뒤 채널이 닫힐 때까지 모든 값을 받아 오름차순으로 정렬해 반환하시오.", "모든 생산자 태스크의 완료를 기다리시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["원본 Sender를 drop했는지 확인한다. 빠뜨리면 테스트의 timeout이 발생한다."],
        tests=["merges_all_producers", "no_inputs", "many_messages"],
        stub="""
use tokio::sync::mpsc;

pub async fn merge_producers(inputs: Vec<Vec<i32>>) -> Vec<i32> {
    todo!()
}
""",
        solution=r"""
use tokio::sync::mpsc;

pub async fn merge_producers(inputs: Vec<Vec<i32>>) -> Vec<i32> {
    let (tx, mut rx) = mpsc::channel(4);
    let mut handles = Vec::with_capacity(inputs.len());
    for input in inputs {
        let tx = tx.clone();
        handles.push(tokio::spawn(async move {
            for value in input {
                if tx.send(value * 10).await.is_err() {
                    break;
                }
            }
            // This producer's tx clone is dropped here.
        }));
    }
    // Drop the original sender; otherwise the channel never closes.
    drop(tx);

    let mut results = Vec::new();
    while let Some(value) = rx.recv().await {
        results.push(value);
    }
    for handle in handles {
        handle.await.expect("producer task panicked");
    }
    results.sort_unstable();
    results
}
""",
        wrong=r"""
use tokio::sync::mpsc;

pub async fn merge_producers(inputs: Vec<Vec<i32>>) -> Vec<i32> {
    let (tx, mut rx) = mpsc::channel(4);
    let mut handles = Vec::new();
    for input in inputs {
        let tx = tx.clone();
        handles.push(tokio::spawn(async move {
            for value in input {
                if tx.send(value * 10).await.is_err() {
                    break;
                }
            }
        }));
    }
    // Wrong: the original tx is still alive, so rx.recv() never returns None.
    let mut results = Vec::new();
    while let Some(value) = rx.recv().await {
        results.push(value);
    }
    for handle in handles {
        handle.await.unwrap();
    }
    results.sort_unstable();
    results
}
""",
        test=r"""
use exercise::merge_producers;
use std::time::{Duration, Instant};

#[tokio::test(start_paused = true)]
async fn merges_all_producers() {
    let inputs = vec![vec![1, 2], vec![], vec![3, 4, 5]];
    let result = tokio::time::timeout(Duration::from_secs(5), merge_producers(inputs))
        .await
        .expect("channel did not close; did you drop the original sender?");
    assert_eq!(result, vec![10, 20, 30, 40, 50]);
}

#[tokio::test(start_paused = true)]
async fn no_inputs() {
    let result = tokio::time::timeout(Duration::from_secs(5), merge_producers(vec![]))
        .await
        .expect("channel did not close");
    assert!(result.is_empty());
}

#[tokio::test(start_paused = true)]
async fn many_messages() {
    let inputs = vec![(0..30).collect(), (30..60).collect(), (60..90).collect()];
    let start = Instant::now();
    let result = tokio::time::timeout(Duration::from_secs(5), merge_producers(inputs))
        .await
        .expect("channel did not close");
    assert_eq!(result.len(), 90);
    assert_eq!(result[0], 0);
    assert_eq!(result[89], 890);
    assert!(result.windows(2).all(|w| w[0] <= w[1]));
    let _ = start;
}
""",
        hints=[
            "각 생산자에 tx.clone()을 넘기고, 원본 tx는 main에서 drop해야 Receiver가 모든 생산자 종료 후 None을 받는다.",
            "let mut handles = ...; for input in inputs { let tx = tx.clone(); handles.push(tokio::spawn(async move { for v in input { tx.send(v*10).await...; } })); } drop(tx); 그다음 rx.recv() 루프로 모으고 handles를 await한 뒤 정렬한다.",
            "1) channel(4) 2) 입력마다 clone을 move한 producer spawn 3) drop(tx) 4) recv 루프로 수집 5) 모든 handle await 6) sort 후 반환.",
        ],
        learned="여러 생산자가 하나의 Receiver로 보내려면 Sender를 clone하고, 원본 Sender까지 drop해야 채널이 닫힌다는 것을 익혔다.",
        why="각 생산자 태스크가 끝나면 각자의 tx clone이 drop되고, main이 원본 tx를 drop했으므로 모든 Sender가 사라진다. 그러면 버퍼를 다 소진한 뒤 recv가 None을 반환한다. 값은 도착 순서가 비결정적이므로 정렬해 결정적으로 만든다.",
        compiler="tx.clone()은 원본을 빌려 새 Sender를 만든다. async move 블록이 clone을 소유하므로 태스크가 끝나면 자동으로 drop된다. 원본 tx는 drop(tx)로 명시적으로 해제한다.",
        runtime="여러 생산자가 하나의 bounded 버퍼를 두고 경쟁한다. capacity가 가득 차면 생산자들이 send에서 기다리고, 소비자가 공간을 만들면 하나씩 깨어난다.",
        mistakes=["원본 tx를 drop하지 않아 recv 루프가 영원히 끝나지 않는 경우", "도착 순서를 입력 순서로 가정하는 경우", "생산자 panic을 await하지 않아 놓치는 경우"],
        real_world="여러 거래소/심볼의 시세 수신 태스크가 하나의 전략 태스크로 이벤트를 보내는 구조가 대표적이다. 종료 시에는 모든 수신 태스크가 Sender를 drop하도록 해 전략 태스크가 정상 종료하게 한다.",
    ),
    ex(
        id="055", slug="sender_clone", title="Sender clone", difficulty="Intermediate", kind="Implementation", time_minutes=7,
        objective="Sender::clone으로 생산자를 늘리고, 각 생산자가 보낸 메시지 수를 정확히 세어 반환한다.",
        theory="Sender::clone은 같은 채널에 연결된 새 핸들을 만든다. 각 clone은 독립적으로 drop될 수 있으며, 채널은 모든 clone이 drop되어야 닫힌다. 이 문제에서는 producers명의 생산자가 각각 per_producer개의 메시지(자기 번호)를 보내고, 원본 Sender를 drop한 뒤 모든 메시지를 수집·정렬한다.",
        apis=["Sender::clone", "mpsc::channel", "drop(tx)", "Vec::sort_unstable"],
        requirements=["producers개의 태스크를 만들고 각각 Sender clone을 넘기시오.", "id번째 생산자는 id를 per_producer번 보내시오.", "원본 Sender를 drop하고 채널이 닫힐 때까지 모든 값을 받아 정렬해 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["Sender::clone을 생산자마다 사용하고 원본을 drop했는지 확인한다."],
        tests=["collects_from_all_senders", "zero_producers", "zero_messages"],
        stub="""
use tokio::sync::mpsc;

pub async fn clone_senders(producers: usize, per_producer: usize) -> Vec<usize> {
    todo!()
}
""",
        solution=r"""
use tokio::sync::mpsc;

pub async fn clone_senders(producers: usize, per_producer: usize) -> Vec<usize> {
    let (tx, mut rx) = mpsc::channel(8);
    let mut handles = Vec::with_capacity(producers);
    for id in 0..producers {
        let tx = tx.clone();
        handles.push(tokio::spawn(async move {
            for _ in 0..per_producer {
                if tx.send(id).await.is_err() {
                    break;
                }
            }
        }));
    }
    drop(tx);

    let mut messages = Vec::new();
    while let Some(id) = rx.recv().await {
        messages.push(id);
    }
    for handle in handles {
        handle.await.expect("producer task panicked");
    }
    messages.sort_unstable();
    messages
}
""",
        wrong=r"""
use tokio::sync::mpsc;

pub async fn clone_senders(producers: usize, _per_producer: usize) -> Vec<usize> {
    // Wrong: forgets to drop the original sender, so the channel never closes when
    // there are no producers, and it never sends per-producer messages.
    let (tx, mut rx) = mpsc::channel(8);
    for id in 0..producers {
        let tx = tx.clone();
        tokio::spawn(async move {
            let _ = tx.send(id).await;
        });
    }
    let mut messages = Vec::new();
    while let Some(id) = rx.recv().await {
        messages.push(id);
    }
    messages.sort_unstable();
    messages
}
""",
        test=r"""
use exercise::clone_senders;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn collects_from_all_senders() {
    let result = tokio::time::timeout(Duration::from_secs(5), clone_senders(3, 2))
        .await
        .expect("channel did not close; was the original sender dropped?");
    assert_eq!(result, vec![0, 0, 1, 1, 2, 2]);
}

#[tokio::test(start_paused = true)]
async fn zero_producers() {
    let result = tokio::time::timeout(Duration::from_secs(5), clone_senders(0, 5))
        .await
        .expect("channel did not close with zero producers");
    assert!(result.is_empty());
}

#[tokio::test(start_paused = true)]
async fn zero_messages() {
    let result = tokio::time::timeout(Duration::from_secs(5), clone_senders(4, 0))
        .await
        .expect("channel did not close");
    assert!(result.is_empty());
}
""",
        hints=[
            "생산자 수만큼 Sender를 clone해 각 태스크에 하나씩 넘긴다. main에 남은 원본 Sender를 drop해야 한다.",
            "for id in 0..producers { let tx = tx.clone(); handles.push(tokio::spawn(async move { for _ in 0..per_producer { tx.send(id).await...; } })); } drop(tx); 이후 rx.recv() 루프로 모으고 정렬한다.",
            "1) channel(8) 2) id마다 clone을 move한 producer spawn 3) drop(tx) 4) recv 루프로 수집 5) handles await 6) sort 후 반환.",
        ],
        learned="Sender clone마다 독립적인 소유자가 생기며, 채널이 닫히려면 원본을 포함한 모든 Sender가 drop되어야 한다는 것을 익혔다.",
        why="producers명의 생산자가 각자 per_producer개를 보내고 태스크가 끝나며 clone을 drop한다. main이 원본을 drop했으므로 producers==0이어도 채널이 즉시 닫힌다. 정렬된 결과에는 각 id가 per_producer번씩 나타난다.",
        compiler="tx.clone()은 원본을 빌려 새 Sender를 만든다. 각 clone은 async move로 태스크에 이동하며, drop(tx) 이후 원본은 사용할 수 없다.",
        runtime="bounded 버퍼 8을 여러 생산자가 공유한다. 소비자가 계속 recv하므로 생산자들은 backpressure를 받으며 모두 전송을 마친다.",
        mistakes=["원본 Sender를 drop하지 않아 producers==0일 때 채널이 닫히지 않는 경우", "per_producer번 대신 한 번만 보내는 경우", "Sender는 Clone이지만 Receiver는 Clone이 아님을 혼동하는 경우"],
        real_world="여러 연결/샤드가 하나의 이벤트 처리 태스크로 메시지를 보낼 때 각 태스크가 Sender clone을 소유한다. 종료 신호를 보내려면 원본을 drop하거나 별도 shutdown 채널을 사용해야 한다.",
    ),
    ex(
        id="056", slug="channel_close_drop", title="채널 종료와 Drop", difficulty="Intermediate", kind="Implementation", time_minutes=7,
        objective="모든 Sender가 drop된 뒤 Receiver가 None을 받아 종료된다는 것을 확인한다.",
        theory="mpsc 채널은 모든 Sender가 drop되면 닫힌다. Receiver는 버퍼에 남은 값을 모두 반환한 뒤 다음 recv()에서 None을 준다. None은 '지금 당장 값이 없다'가 아니라 '앞으로도 값이 오지 않는다'는 종료 신호다. recv 루프를 while let Some으로 쓰면 이 종료를 자연스럽게 처리할 수 있다.",
        apis=["mpsc::channel", "Sender drop", "Receiver::recv -> Option<T>", "while let Some"],
        requirements=["capacity 2인 채널을 만드시오.", "생산자 태스크에서 values를 순서대로 보내고 Sender를 drop하시오.", "Receiver가 None을 받을 때까지 모든 값을 수집하시오.", "(수집한 값들, None으로 정상 종료되었는지 여부)를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        tests=["drains_values_and_reports_closed", "empty_channel_is_closed", "more_values_than_capacity"],
        stub="""
use tokio::sync::mpsc;

pub async fn collect_after_close(values: Vec<i32>) -> (Vec<i32>, bool) {
    todo!()
}
""",
        solution=r"""
use tokio::sync::mpsc;

pub async fn collect_after_close(values: Vec<i32>) -> (Vec<i32>, bool) {
    let (tx, mut rx) = mpsc::channel(2);
    let producer = tokio::spawn(async move {
        for value in values {
            tx.send(value).await.expect("receiver dropped early");
        }
        // tx drops here, closing the channel after buffered values are drained.
    });

    let mut collected = Vec::new();
    let mut closed = false;
    loop {
        match rx.recv().await {
            Some(value) => collected.push(value),
            None => {
                closed = true;
                break;
            }
        }
    }
    producer.await.expect("producer task panicked");
    (collected, closed)
}
""",
        wrong=r"""
use tokio::sync::mpsc;

pub async fn collect_after_close(values: Vec<i32>) -> (Vec<i32>, bool) {
    // Wrong: try_recv returns Empty while the producer is still running, and the
    // function never waits for the None ("closed") signal.
    let (tx, mut rx) = mpsc::channel(2);
    tokio::spawn(async move {
        for value in values {
            if tx.send(value).await.is_err() {
                break;
            }
        }
    });
    let mut collected = Vec::new();
    while let Ok(value) = rx.try_recv() {
        collected.push(value);
    }
    (collected, false)
}
""",
        test=r"""
use exercise::collect_after_close;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn drains_values_and_reports_closed() {
    let (values, closed) = tokio::time::timeout(
        Duration::from_secs(5),
        collect_after_close(vec![1, 2, 3, 4, 5]),
    )
    .await
    .expect("collect_after_close timed out");
    assert_eq!(values, vec![1, 2, 3, 4, 5]);
    assert!(closed);
}

#[tokio::test(start_paused = true)]
async fn empty_channel_is_closed() {
    let (values, closed) = tokio::time::timeout(Duration::from_secs(5), collect_after_close(vec![]))
        .await
        .expect("collect_after_close timed out");
    assert!(values.is_empty());
    assert!(closed);
}

#[tokio::test(start_paused = true)]
async fn more_values_than_capacity() {
    let input: Vec<i32> = (1..=50).collect();
    let (values, closed) = tokio::time::timeout(Duration::from_secs(5), collect_after_close(input.clone()))
        .await
        .expect("collect_after_close timed out");
    assert_eq!(values, input);
    assert!(closed);
}
""",
        hints=[
            "recv()는 값이 있으면 Some(v), 모든 Sender가 drop되어 채널이 닫히면 None을 준다. None을 받을 때까지 loop로 돌아야 한다.",
            "loop { match rx.recv().await { Some(v) => collected.push(v), None => { closed = true; break; } } } 생산자는 모든 값을 보낸 뒤 tx를 drop한다.",
            "1) channel(2) 2) producer spawn (send 후 tx drop) 3) loop match rx.recv().await로 Some은 push, None은 closed=true 후 break 4) producer.await 5) (collected, closed) 반환.",
        ],
        learned="채널 종료는 None으로 표현되며, 버퍼에 남은 값을 모두 소진한 뒤에야 None을 받는다는 것을 익혔다.",
        why="생산자가 값을 보낼 때마다 소비자가 recv로 꺼내므로 capacity 2여도 50개가 모두 전달된다. 생산자가 끝나며 tx가 drop되면 더 이상 Sender가 없으므로 버퍼가 빈 뒤 recv가 None을 반환한다. closed가 true가 된다.",
        compiler="rx.recv()의 반환 타입은 Option<i32>다. match로 Some과 None을 모두 처리하므로 exhaustiveness가 보장된다.",
        runtime="Sender가 하나도 남지 않으면 런타임은 Receiver를 즉시 깨워 None을 반환하게 한다. try_recv는 이 대기 없이 즉시 Empty를 반환하므로 종료와 구분할 수 없다.",
        mistakes=["try_recv의 Empty를 채널 종료로 착각하는 경우", "Sender를 하나 남겨 두어 None이 오지 않는 경우", "None을 받은 뒤 다시 recv를 호출해도 계속 None이 온다는 것을 모르는 경우"],
        real_world="액터/워커가 종료될 때 '입력 채널이 닫혔다'를 종료 신호로 사용하는 것이 일반적이다. 다만 비정상 종료까지 구분하려면 별도 oneshot/CancellationToken이나 종료 메시지를 함께 쓰는 경우가 많다.",
    ),
    ex(
        id="057", slug="bounded_channel", title="Bounded Channel", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=7,
        objective="bounded channel의 capacity만큼만 try_send가 성공하고 그 다음은 Full이 된다는 것을 관찰한다.",
        theory="mpsc::channel(capacity)의 버퍼는 최대 capacity개를 담는다. 소비자가 아직 아무것도 recv하지 않았을 때 try_send를 반복하면 capacity개까지는 Ok, 그 다음은 TrySendError::Full이 된다. 소비자가 하나를 꺼내면 공간이 생겨 다시 보낼 수 있다. unbounded_channel에는 이런 Full이 없다.",
        apis=["mpsc::channel(capacity)", "Sender::try_send", "TrySendError::Full", "Receiver::try_recv"],
        requirements=["capacity가 0이면 1로 간주하시오.", "채널을 만들고 아무도 소비하지 않은 상태에서 attempts번 try_send를 시도해 성공 개수를 세시오.", "Full을 만나면 즉시 중단하시오.", "마지막에 버퍼에서 꺼낸 값의 개수를 세시오.", "(성공한 send 수, 꺼낸 값 수)를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "unbounded_channel을 사용하지 마시오."],
        tests=["stops_at_capacity", "accepts_fewer_than_capacity", "zero_attempts_and_zero_capacity", "drains_exactly_accepted"],
        stub="""
use tokio::sync::mpsc;

pub async fn fill_until_full(capacity: usize, attempts: usize) -> (usize, usize) {
    todo!()
}
""",
        solution=r"""
use tokio::sync::mpsc;

pub async fn fill_until_full(capacity: usize, attempts: usize) -> (usize, usize) {
    let capacity = capacity.max(1);
    let (tx, mut rx) = mpsc::channel::<usize>(capacity);
    let mut accepted = 0usize;
    for value in 0..attempts {
        match tx.try_send(value) {
            Ok(()) => accepted += 1,
            Err(mpsc::error::TrySendError::Full(_)) => break,
            Err(mpsc::error::TrySendError::Closed(_)) => break,
        }
    }
    let mut drained = 0usize;
    while rx.try_recv().is_ok() {
        drained += 1;
    }
    (accepted, drained)
}
""",
        wrong=r"""
use tokio::sync::mpsc;

pub async fn fill_until_full(capacity: usize, attempts: usize) -> (usize, usize) {
    // Wrong: an unbounded channel never reports Full, so every attempt is accepted.
    let capacity = capacity.max(1);
    let (tx, mut rx) = mpsc::unbounded_channel::<usize>();
    let _ = capacity;
    let mut accepted = 0usize;
    for value in 0..attempts {
        if tx.send(value).is_ok() {
            accepted += 1;
        }
    }
    let mut drained = 0usize;
    while rx.try_recv().is_ok() {
        drained += 1;
    }
    (accepted, drained)
}
""",
        test=r"""
use exercise::fill_until_full;

#[tokio::test]
async fn stops_at_capacity() {
    assert_eq!(fill_until_full(2, 5).await, (2, 2));
    assert_eq!(fill_until_full(1, 3).await, (1, 1));
}

#[tokio::test]
async fn accepts_fewer_than_capacity() {
    assert_eq!(fill_until_full(5, 2).await, (2, 2));
    assert_eq!(fill_until_full(3, 3).await, (3, 3));
}

#[tokio::test]
async fn zero_attempts_and_zero_capacity() {
    assert_eq!(fill_until_full(3, 0).await, (0, 0));
    // capacity 0 is treated as 1.
    assert_eq!(fill_until_full(0, 2).await, (1, 1));
}

#[tokio::test]
async fn drains_exactly_accepted() {
    let (accepted, drained) = fill_until_full(4, 10).await;
    assert_eq!(accepted, 4);
    assert_eq!(drained, accepted);
}
""",
        hints=[
            "mpsc::channel(capacity)의 capacity가 버퍼 크기다. 소비하지 않은 상태에서 try_send를 반복하면 capacity개 뒤에는 TrySendError::Full이 온다.",
            "for value in 0..attempts { match tx.try_send(value) { Ok(()) => accepted += 1, Err(_) => break } } 그다음 while rx.try_recv().is_ok() { drained += 1; }",
            "1) capacity = capacity.max(1) 2) channel(capacity) 3) try_send 루프, Ok만 세고 에러에서 break 4) try_recv 루프로 drained 계산 5) (accepted, drained) 반환.",
        ],
        learned="bounded channel이 capacity까지만 버퍼링하고 그 이후 send를 거부/대기시킨다는 것과 unbounded와의 차이를 확인했다.",
        why="소비자가 없으므로 버퍼는 capacity에서 가득 차고 다음 try_send는 Full을 반환한다. 이후 try_recv로 capacity개를 모두 꺼내면 drained==accepted가 된다. unbounded 채널은 attempts 전부를 받아 capacity를 무시한다.",
        compiler="try_send의 반환 타입은 Result<(), TrySendError<T>>다. Full과 Closed를 구분해 match로 처리하면 값이 버려질 때의 소유권도 자연스럽게 처리된다.",
        runtime="tokio::sync::mpsc의 bound는 capacity다. send().await는 Full일 때 공간이 생길 때까지 기다리지만 try_send는 즉시 에러를 반환한다.",
        mistakes=["try_send에서 Err를 만나도 계속 보내려는 경우", "unbounded_channel을 습관적으로 사용해 메모리 상한을 없애는 경우", "capacity 0을 허용한다고 생각하는 경우(mpsc::channel(0)은 panic)"],
        real_world="시세 버스트 동안 큐가 무한정 커지지 않게 하려면 bounded channel과 명시적인 과부하 정책(대기, 거부, 오래된 것 버리기)이 필요하다. Chapter 10과 13에서 이 정책을 다룬다.",
    ),
    ex(
        id="058", slug="backpressure", title="Backpressure", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=8,
        objective="소비자가 받지 않으면 생산자가 capacity에서 멈춘다는 backpressure를 AtomicUsize로 관찰한다.",
        theory="bounded 채널에서 생산자가 capacity개를 채우면 다음 send().await는 소비자가 공간을 만들 때까지 완료되지 않는다. 이 문제에서는 생산자가 보낸 개수를 AtomicUsize로 세고, main이 잠시 yield한 뒤 그 값을 읽어 소비 전 진행량을 측정한다. 그다음 main이 모두 소비하면 생산자가 다시 진행해 모든 항목을 보낸다.",
        apis=["mpsc::channel", "send().await blocking on full buffer", "Arc<AtomicUsize>", "tokio::task::yield_now"],
        requirements=["capacity가 0이면 1로 간주하시오.", "생산자 태스크가 0..items를 send().await로 보내며 성공할 때마다 sent 카운터를 1 증가시키시오.", "main은 yield_now().await 한 번 뒤 sent 값을 읽어 consume 전 진행량으로 기록하시오.", "그 후 모두 소비하고 생산자 완료를 기다려 (소비 전 sent 수, 최종 소비 수)를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "unbounded_channel을 사용하지 마시오."],
        tests=["producer_blocks_at_capacity", "more_items_than_capacity", "items_fit_without_blocking", "zero_items"],
        stub="""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::mpsc;

pub async fn backpressure_probe(capacity: usize, items: usize) -> (usize, usize) {
    todo!()
}
""",
        solution=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::mpsc;

pub async fn backpressure_probe(capacity: usize, items: usize) -> (usize, usize) {
    let capacity = capacity.max(1);
    let (tx, mut rx) = mpsc::channel::<usize>(capacity);
    let sent = Arc::new(AtomicUsize::new(0));
    let producer_sent = Arc::clone(&sent);
    let producer = tokio::spawn(async move {
        for item in 0..items {
            if tx.send(item).await.is_err() {
                break;
            }
            producer_sent.fetch_add(1, Ordering::SeqCst);
        }
    });

    // Let the producer run until it either finishes or blocks on a full channel.
    tokio::task::yield_now().await;
    let sent_before_consuming = sent.load(Ordering::SeqCst);

    let mut received = 0usize;
    while rx.recv().await.is_some() {
        received += 1;
    }
    producer.await.expect("producer task panicked");
    (sent_before_consuming, received)
}
""",
        wrong=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::mpsc;

pub async fn backpressure_probe(capacity: usize, items: usize) -> (usize, usize) {
    // Wrong: an unbounded channel lets the producer run through every item before
    // the consumer starts, so no backpressure is ever observed.
    let _ = capacity;
    let (tx, mut rx) = mpsc::unbounded_channel::<usize>();
    let sent = Arc::new(AtomicUsize::new(0));
    let producer_sent = Arc::clone(&sent);
    let producer = tokio::spawn(async move {
        for item in 0..items {
            if tx.send(item).is_ok() {
                producer_sent.fetch_add(1, Ordering::SeqCst);
            }
        }
    });
    tokio::task::yield_now().await;
    let before = sent.load(Ordering::SeqCst);
    let mut received = 0usize;
    while rx.recv().await.is_some() {
        received += 1;
    }
    producer.await.unwrap();
    (before, received)
}
""",
        test=r"""
use exercise::backpressure_probe;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn producer_blocks_at_capacity() {
    let (sent_before, received) = tokio::time::timeout(Duration::from_secs(5), backpressure_probe(2, 5))
        .await
        .expect("backpressure_probe timed out");
    assert_eq!(sent_before, 2, "producer must stop once the 2-slot buffer is full");
    assert_eq!(received, 5);
}

#[tokio::test(start_paused = true)]
async fn more_items_than_capacity() {
    let (sent_before, received) = tokio::time::timeout(Duration::from_secs(5), backpressure_probe(3, 10))
        .await
        .expect("backpressure_probe timed out");
    assert_eq!(sent_before, 3);
    assert_eq!(received, 10);
}

#[tokio::test(start_paused = true)]
async fn items_fit_without_blocking() {
    let (sent_before, received) = tokio::time::timeout(Duration::from_secs(5), backpressure_probe(3, 3))
        .await
        .expect("backpressure_probe timed out");
    assert_eq!(sent_before, 3);
    assert_eq!(received, 3);
}

#[tokio::test(start_paused = true)]
async fn zero_items() {
    let (sent_before, received) = tokio::time::timeout(Duration::from_secs(5), backpressure_probe(2, 0))
        .await
        .expect("backpressure_probe timed out");
    assert_eq!((sent_before, received), (0, 0));
}
""",
        hints=[
            "생산자는 capacity개를 보내면 다음 send에서 Pending이 된다. main이 yield_now().await로 생산자에게 실행 기회를 준 뒤 sent 값을 읽으면 capacity가 보인다.",
            "channel(capacity.max(1))을 만들고 producer가 send 성공마다 Arc<AtomicUsize>를 fetch_add한다. yield 후 sent를 읽고, 그다음 rx.recv() 루프를 돌려 모두 소비하고 producer를 await한다.",
            "1) channel(cap) 2) producer spawn: for item in 0..items { tx.send(item).await; sent.fetch_add(1) } 3) yield_now().await 4) before = sent.load() 5) rx.recv() 루프로 count 6) producer.await 7) (before, received) 반환.",
        ],
        learned="bounded 채널에서 소비자가 느리면 생산자가 capacity 지점에서 자연스럽게 멈추는 backpressure를 카운터로 관찰했다.",
        why="capacity 2이면 생산자는 두 번의 send를 완료하고 세 번째 send에서 Pending이 된다. main이 yield한 시점에 sent는 2다. 이후 main이 recv를 반복하면 공간이 생길 때마다 생산자가 깨어나 남은 항목을 보내고, 최종적으로 5개가 모두 소비된다.",
        compiler="AtomicUsize는 Arc로 공유되어 생산자 태스크와 main이 동시에 접근한다. send().await의 Future가 tx를 소유하므로 생산자가 끝나면 채널이 닫힌다.",
        runtime="send().await는 버퍼가 가득 차면 Pending이 되어 워커를 막지 않는다. 공간이 생기면 저장된 waker를 통해 생산자 태스크가 재개된다. unbounded 채널에는 이 지점이 없다.",
        mistakes=["producer를 spawn하지 않고 main에서 먼저 send만 하면 capacity에서 deadlock이 나는 경우", "yield 없이 바로 sent를 읽어 생산자가 아직 실행되지 않은 0을 보는 경우", "try_send로 바꿔 backpressure 대신 메시지를 버리는 경우"],
        real_world="시세 버스트나 주문 폭주 때 메모리 사용을 제한하는 기본 수단이 bounded channel이다. 생산자는 소비자 속도에 맞춰 자연스럽게 throttling된다. 하지만 지연에 민감한 시스템에서는 대기 대신 드롭/거부 정책을 선택하기도 한다(Exercise 081).",
    ),
    ex(
        id="059", slug="producer_consumer_pipeline", title="Producer-Consumer 시스템", difficulty="Advanced", kind="Mini Project", time_minutes=15,
        objective="두 단계 변환 파이프라인을 bounded mpsc 채널 두 개로 연결하고, 모든 Sender가 적시에 drop되어 정상 종료되게 한다.",
        theory="producer -> stage1(×2) -> stage2(+1) -> collector 구조를 만든다. producer는 첫 채널로 보내고 Sender를 drop한다. stage1은 첫 채널에서 받아 두 번째 채널로 보내고 자신의 Sender를 drop한다. collector는 두 번째 채널이 닫힐 때까지 받는다. capacity가 작아도 각 단계가 동시에 동작하므로 backpressure가 전파되며 데이터 손실 없이 흐른다. 단계별로 '들고 있는 Sender'가 하나라도 남으면 종료되지 않는다.",
        apis=["mpsc::channel", "tokio::spawn", "while let Some", "Sender drop", "backpressure pipeline"],
        requirements=["capacity가 0이면 1로 간주하시오.", "producer는 items를 순서대로 첫 채널에 보내고 Sender를 drop하시오.", "stage1은 받은 v를 v*2로 변환해 둘째 채널로 보내고 Sender를 drop하시오.", "collector는 둘째 채널이 닫힐 때까지 결과를 모아 순서대로 반환하시오.", "두 태스크의 panic을 await로 확인하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["stage1과 collector가 각 단계에서 Sender를 남기지 않고 drop하는지 확인한다."],
        tests=["transforms_in_order", "handles_empty_input", "works_with_capacity_one_and_many_items"],
        stub="""
use tokio::sync::mpsc;

pub async fn transform_pipeline(items: Vec<u64>, capacity: usize) -> Vec<u64> {
    todo!()
}
""",
        solution=r"""
use tokio::sync::mpsc;

pub async fn transform_pipeline(items: Vec<u64>, capacity: usize) -> Vec<u64> {
    let cap = capacity.max(1);
    let (input_tx, mut input_rx) = mpsc::channel::<u64>(cap);
    let (output_tx, mut output_rx) = mpsc::channel::<u64>(cap);

    let producer = tokio::spawn(async move {
        for item in items {
            if input_tx.send(item).await.is_err() {
                break;
            }
        }
        // input_tx drops here
    });

    let stage1 = tokio::spawn(async move {
        while let Some(value) = input_rx.recv().await {
            if output_tx.send(value * 2).await.is_err() {
                break;
            }
        }
        // output_tx drops here, closing the output channel
    });

    let mut results = Vec::new();
    while let Some(value) = output_rx.recv().await {
        results.push(value + 1);
    }
    producer.await.expect("producer task panicked");
    stage1.await.expect("stage1 task panicked");
    results
}
""",
        wrong=r"""
use tokio::sync::mpsc;

pub async fn transform_pipeline(items: Vec<u64>, capacity: usize) -> Vec<u64> {
    let cap = capacity.max(1);
    let (input_tx, mut input_rx) = mpsc::channel::<u64>(cap);
    let (output_tx, mut output_rx) = mpsc::channel::<u64>(cap);
    // Wrong: keeps an extra output sender alive while collecting, so output_rx
    // never sees the channel close and the collector waits forever.
    let _leaked_sender = output_tx.clone();

    let producer = tokio::spawn(async move {
        for item in items {
            if input_tx.send(item).await.is_err() {
                break;
            }
        }
    });
    let stage1 = tokio::spawn(async move {
        while let Some(value) = input_rx.recv().await {
            if output_tx.send(value * 2).await.is_err() {
                break;
            }
        }
    });

    let mut results = Vec::new();
    while let Some(value) = output_rx.recv().await {
        results.push(value + 1);
    }
    producer.await.unwrap();
    stage1.await.unwrap();
    results
}
""",
        test=r"""
use exercise::transform_pipeline;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn transforms_in_order() {
    let result = tokio::time::timeout(Duration::from_secs(5), transform_pipeline(vec![1, 2, 3, 4, 5], 2))
        .await
        .expect("pipeline did not shut down");
    assert_eq!(result, vec![3, 5, 7, 9, 11]);
}

#[tokio::test(start_paused = true)]
async fn handles_empty_input() {
    let result = tokio::time::timeout(Duration::from_secs(5), transform_pipeline(vec![], 1))
        .await
        .expect("pipeline did not shut down");
    assert!(result.is_empty());
}

#[tokio::test(start_paused = true)]
async fn works_with_capacity_one_and_many_items() {
    let items: Vec<u64> = (0..200).collect();
    let result = tokio::time::timeout(Duration::from_secs(5), transform_pipeline(items.clone(), 1))
        .await
        .expect("pipeline did not shut down");
    assert_eq!(result.len(), 200);
    for (index, value) in result.iter().enumerate() {
        assert_eq!(*value, (index as u64) * 2 + 1);
    }
}
""",
        hints=[
            "세 단계를 각각 태스크로 분리한다: producer -> stage1 -> collector. 각 단계는 입력 채널의 Sender가 모두 drop되면 recv가 None을 받아 루프를 끝내고, 자신의 출력 Sender도 drop된다.",
            "input 채널과 output 채널을 각각 capacity로 만든다. producer는 input_tx를 move해 보내고, stage1은 input_rx와 output_tx를 move해 v*2를 보내며, main은 output_rx에서 받아 +1 한다. output_tx를 main에서 clone해 두면 절대 닫히지 않으므로 주의한다.",
            "1) input/output channel 생성 2) producer spawn (items.send) 3) stage1 spawn (recv → *2 → send) 4) main은 output_rx.recv 루프로 +1 수집 5) producer/stage1 await 6) 결과 반환.",
        ],
        learned="여러 단계의 producer-consumer 파이프라인에서 각 단계가 자신의 Sender를 정확히 drop해야 종료가 전파되며, bounded 채널이 단계 사이 backpressure를 자연스럽게 만든다는 것을 익혔다.",
        why="producer가 items를 모두 보내고 input_tx를 drop하면 stage1의 recv가 None을 만난다. 그러면 stage1도 output_tx를 drop해 main의 recv 루프가 끝난다. capacity가 1이어도 세 태스크가 동시에 진행하며 생산/소비를 번갈아 하므로 deadlock 없이 200개가 흐른다.",
        compiler="각 Sender/Receiver가 async move 블록으로 이동하므로 소유권이 명확하다. 원본을 main에 남겨 두면 컴파일은 되지만 런타임에 채널이 닫히지 않는다.",
        runtime="bounded 채널이 가득 차면 앞 단계가 Pending이 되고, 뒤 단계가 소비하면 공간이 생겨 깨어난다. backpressure가 파이프라인 전체로 전파된다.",
        mistakes=["main에서 output_tx를 clone해 들고 있어 collector가 끝나지 않는 경우", "stage1에서 recv 루프를 끝내지 않거나 Sender를 어딘가에 저장하는 경우", "각 태스크의 JoinHandle을 await하지 않아 panic을 놓치는 경우"],
        real_world="시세 파서 -> 정규화 -> 전략 -> 주문이라는 거래 시스템 파이프라인의 축소판이다. 각 단계 사이 bounded 채널을 두면 느린 단계가 앞 단계를 자연스럽게 제어한다. 최종 프로젝트(Chapter 13)에서 이 구조를 다시 사용한다.",
    ),
]
