from ._base import ex

CHAPTER = {
    "code": "11",
    "title": "Async I/O",
    "dir": "11_async_io",
    "summary": "AsyncRead/AsyncWrite, TcpListener/TcpStream, echo server, 다중 연결, 프레이밍, length-prefixed 프로토콜",
    "intro": """
Tokio의 I/O는 `AsyncRead`/`AsyncWrite` 트레이트와 `TcpListener`/`TcpStream`을 중심으로 구성된다. `read().await`는 데이터가 준비되지 않았을 때 스레드를 막지 않고 Pending을 반환한다. 테스트에서는 `tokio::io::duplex`로 메모리 안 파이프를 만들어 실제 네트워크 없이 partial read/write와 프레이밍을 결정적으로 검증한다.

TCP 테스트는 항상 `127.0.0.1:0`으로 바인딩해 OS가 빈 포트를 배정하게 한다. 고정 포트를 사용하지 않으므로 테스트가 병렬로 실행되어도 포트 충돌이 없다. 모든 네트워크 테스트에는 timeout을 적용해 서버/클라이언트 버그가 무한 대기로 이어지지 않게 한다.

프레이밍(framing)은 바이트 스트림 위에 메시지 경계를 만드는 일이다. TCP는 메시지 경계를 보존하지 않으므로 "한 번의 read == 한 메시지"가 아니다. newline-delimited framing과 length-prefixed framing을 직접 구현하며 `read_exact`가 부분 읽기를 처리하는 방식을 익힌다.
""",
    "goals": [
        "AsyncReadExt/AsyncWriteExt로 바이트 스트림을 읽고 쓰고, duplex로 deadlock 없는 양방향 통신을 구성한다.",
        "TcpListener를 127.0.0.1:0에 바인딩하고 accept/connect를 수행한다.",
        "연결마다 태스크를 spawn해 여러 클라이언트를 동시에 처리한다.",
        "partial read를 처리하는 newline 기반 프레이밍을 구현한다.",
        "length-prefixed 프레이밍으로 메시지 경계를 보존하는 프로토콜을 구현한다.",
    ],
    "notes": "모든 API는 io::Result를 사용하고 테스트는 localhost에서만 동작한다. 외부 인터넷이나 실제 거래소 API에는 접속하지 않는다.",
    "docs": [
        ("tokio::io - AsyncRead / AsyncWrite", "https://docs.rs/tokio/latest/tokio/io/index.html"),
        ("tokio::net::TcpListener", "https://docs.rs/tokio/latest/tokio/net/struct.TcpListener.html"),
        ("tokio::net::TcpStream", "https://docs.rs/tokio/latest/tokio/net/struct.TcpStream.html"),
        ("Tokio Tutorial - I/O", "https://tokio.rs/tokio/tutorial/io"),
        ("Tokio Tutorial - Framing", "https://tokio.rs/tokio/tutorial/framing"),
    ],
}

EXERCISES = [
    ex(
        id="082", slug="async_read_write", title="AsyncRead / AsyncWrite", difficulty="Intermediate", kind="Implementation", time_minutes=8,
        objective="tokio::io::duplex로 양방향 스트림을 만들고 AsyncWriteExt와 AsyncReadExt를 동시에 실행해 데이터를 에코한다.",
        theory="AsyncWriteExt::write_all은 버퍼를 끝까지 쓰고, shutdown은 쓰기 방향을 닫아 상대가 EOF를 보게 한다. AsyncReadExt::read_to_end는 EOF까지 모두 읽는다. duplex(capacity)는 양 끝이 연결된 메모리 내 스트림 쌍을 만든다. 버퍼보다 큰 데이터를 쓰면서 같은 태스크에서 나중에 읽으면 가득 찬 버퍼 때문에 멈추므로, 쓰기와 읽기를 tokio::join!으로 동시에 진행해야 한다.",
        apis=["tokio::io::duplex", "AsyncWriteExt::write_all", "AsyncWriteExt::shutdown", "AsyncReadExt::read_to_end", "tokio::join!"],
        requirements=["duplex(64)로 연결된 두 스트림을 만드시오.", "한쪽에 input을 write_all하고 shutdown하시오.", "다른 쪽에서 read_to_end로 모두 읽어 Vec<u8>로 반환하시오.", "쓰기와 읽기는 동시에 진행되어야 하며 버퍼보다 큰 입력도 처리해야 하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        tests=["empty_input", "roundtrips_small_payload", "roundtrips_payload_larger_than_buffer", "handles_binary_bytes"],
        stub="""
use tokio::io::{AsyncReadExt, AsyncWriteExt};

pub async fn echo_bytes(input: &[u8]) -> Vec<u8> {
    todo!()
}
""",
        solution=r"""
use tokio::io::{AsyncReadExt, AsyncWriteExt};

pub async fn echo_bytes(input: &[u8]) -> Vec<u8> {
    let (mut writer, mut reader) = tokio::io::duplex(64);
    let write_half = async {
        writer.write_all(input).await?;
        writer.shutdown().await?;
        Ok::<(), std::io::Error>(())
    };
    let read_half = async {
        let mut buffer = Vec::new();
        reader.read_to_end(&mut buffer).await?;
        Ok::<Vec<u8>, std::io::Error>(buffer)
    };
    let (write_result, read_result) = tokio::join!(write_half, read_half);
    write_result.expect("duplex write failed");
    read_result.expect("duplex read failed")
}
""",
        wrong=r"""
use tokio::io::{AsyncReadExt, AsyncWriteExt};

pub async fn echo_bytes(input: &[u8]) -> Vec<u8> {
    // Wrong: writes everything before reading anything, so input larger than the
    // 64-byte duplex buffer blocks forever. It also reads at most 16 bytes.
    let (mut writer, mut reader) = tokio::io::duplex(64);
    writer.write_all(input).await.unwrap();
    let mut buffer = vec![0u8; 16];
    let n = reader.read(&mut buffer).await.unwrap();
    buffer.truncate(n);
    buffer
}
""",
        test=r"""
use exercise::echo_bytes;
use std::time::Duration;

async fn with_timeout(input: Vec<u8>) -> Vec<u8> {
    tokio::time::timeout(Duration::from_secs(2), echo_bytes(&input))
        .await
        .expect("echo_bytes deadlocked")
}

#[tokio::test(start_paused = true)]
async fn empty_input() {
    assert_eq!(with_timeout(vec![]).await, Vec::<u8>::new());
}

#[tokio::test(start_paused = true)]
async fn roundtrips_small_payload() {
    assert_eq!(with_timeout(b"hello".to_vec()).await, b"hello");
}

#[tokio::test(start_paused = true)]
async fn roundtrips_payload_larger_than_buffer() {
    let payload: Vec<u8> = (0..500u32).map(|i| (i % 251) as u8).collect();
    assert_eq!(with_timeout(payload.clone()).await, payload);
}

#[tokio::test(start_paused = true)]
async fn handles_binary_bytes() {
    let payload: Vec<u8> = (0..=255u8).collect();
    assert_eq!(with_timeout(payload.clone()).await, payload);
}
""",
        hints=[
            "duplex 버퍼(64)보다 큰 데이터를 쓰려면 쓰는 쪽과 읽는 쪽이 동시에 움직여야 한다. tokio::join!으로 쓰기 Future와 읽기 Future를 함께 실행한다.",
            "let (mut writer, mut reader) = tokio::io::duplex(64); write_half = async { writer.write_all(input).await?; writer.shutdown().await?; Ok(()) }; read_half = async { let mut buf=Vec::new(); reader.read_to_end(&mut buf).await?; Ok(buf) }; join!(write_half, read_half).",
            "1) duplex(64) 2) 쓰기 async 블록: write_all → shutdown 3) 읽기 async 블록: read_to_end 4) join! 5) 두 Result를 unwrap하고 읽은 Vec 반환.",
        ],
        learned="AsyncWriteExt와 AsyncReadExt가 Future를 반환하며, duplex 스트림에서 쓰기와 읽기를 동시에 진행해야 버퍼 크기와 무관하게 deadlock 없이 에코할 수 있다는 것을 익혔다.",
        why="duplex의 버퍼가 64바이트이므로 500바이트 write_all은 64바이트를 채운 뒤 상대가 읽기를 시작해야 계속된다. join!이 쓰기와 읽기 Future를 번갈아 poll하므로 읽기가 버퍼를 비우고 쓰기가 이어져 모두 전달된다. shutdown 후 reader는 EOF를 보고 read_to_end가 끝난다.",
        compiler="write_all은 &[u8]을 빌려 Future를 만들고, input은 함수 수명 동안 유효하다. join!의 두 async 블록이 각각 writer와 reader를 가변으로 빌리지만 서로 다른 객체이므로 borrow 충돌이 없다.",
        runtime="duplex는 capacity만큼의 내부 버퍼를 가진 두 스트림을 만들고, 한쪽 write가 다른 쪽 read로 이어진다. 버퍼가 가득 차면 write는 Pending, 비면 깨어난다. read는 데이터가 없으면 Pending이다.",
        mistakes=["순서대로 write_all(input).await 후 read_to_end().await를 호출해 버퍼보다 큰 입력에서 deadlock이 나는 경우", "shutdown을 호출하지 않아 read_to_end가 EOF를 기다리며 멈추는 경우", "read를 한 번만 호출하고 전체 데이터가 읽혔다고 가정하는 경우"],
        real_world="TCP 소켓도 AsyncRead+AsyncWrite를 구현하므로 같은 패턴이 적용된다. 다만 실제 TCP에서는 write_all과 read_to_end를 별도 태스크나 select!로 분리하는 경우가 많다. shutdown은 half-close로, 상대에게 더 보낼 데이터가 없음을 알린다.",
    ),
    ex(
        id="083", slug="tcp_listener", title="TCP Listener", difficulty="Intermediate", kind="Implementation", time_minutes=6,
        objective="TcpListener를 127.0.0.1:0에 바인딩하고 실제 할당된 로컬 주소를 반환하며 연결을 수락한다.",
        theory="TcpListener::bind((\"127.0.0.1\", 0)).await는 localhost의 빈 포트를 OS가 배정하게 한다. local_addr()로 실제 주소를 얻을 수 있다. 테스트가 고정 포트를 쓰지 않으므로 병렬 실행에서도 충돌하지 않는다. accept().await는 연결이 올 때까지 Pending이며 (TcpStream, peer_addr)를 반환한다.",
        apis=["tokio::net::TcpListener", "TcpListener::bind", "TcpListener::local_addr", "TcpListener::accept"],
        requirements=["127.0.0.1:0에 TcpListener를 바인딩하시오.", "실제 local_addr을 얻어 (listener, addr)로 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "고정 포트를 사용하지 마시오."],
        tests=["binds_loopback_ephemeral_port", "accepts_a_client_connection", "two_listeners_get_distinct_ports"],
        stub="""
use std::net::SocketAddr;
use tokio::net::TcpListener;

pub async fn bind_ephemeral() -> std::io::Result<(TcpListener, SocketAddr)> {
    todo!()
}
""",
        solution=r"""
use std::net::SocketAddr;
use tokio::net::TcpListener;

pub async fn bind_ephemeral() -> std::io::Result<(TcpListener, SocketAddr)> {
    let listener = TcpListener::bind(("127.0.0.1", 0)).await?;
    let addr = listener.local_addr()?;
    Ok((listener, addr))
}
""",
        wrong=r"""
use std::net::SocketAddr;
use tokio::net::TcpListener;

pub async fn bind_ephemeral() -> std::io::Result<(TcpListener, SocketAddr)> {
    // Wrong: binds an ephemeral port but reports port 0 instead of the real local_addr.
    let listener = TcpListener::bind(("127.0.0.1", 0)).await?;
    Ok((listener, SocketAddr::from(([127, 0, 0, 1], 0))))
}
""",
        test=r"""
use exercise::bind_ephemeral;
use std::time::Duration;
use tokio::net::TcpStream;

#[tokio::test]
async fn binds_loopback_ephemeral_port() {
    let (_listener, addr) = bind_ephemeral().await.unwrap();
    assert!(addr.ip().is_loopback(), "must bind localhost: {addr}");
    assert_ne!(addr.port(), 0, "must report the actual assigned port");
}

#[tokio::test]
async fn accepts_a_client_connection() {
    let (listener, addr) = bind_ephemeral().await.unwrap();
    let client = TcpStream::connect(addr).await.unwrap();
    let client_addr = client.local_addr().unwrap();
    let (stream, peer) = tokio::time::timeout(Duration::from_secs(5), listener.accept())
        .await
        .expect("accept timed out")
        .unwrap();
    assert_eq!(peer, client_addr);
    assert_eq!(stream.peer_addr().unwrap(), client_addr);
}

#[tokio::test]
async fn two_listeners_get_distinct_ports() {
    let (_first, a) = bind_ephemeral().await.unwrap();
    let (_second, b) = bind_ephemeral().await.unwrap();
    assert_ne!(a.port(), b.port());
}
""",
        hints=[
            "TcpListener::bind에 \"127.0.0.1:0\" 또는 (\"127.0.0.1\", 0)을 넘기면 OS가 빈 포트를 고른다.",
            "let listener = TcpListener::bind((\"127.0.0.1\", 0)).await?; let addr = listener.local_addr()?; Ok((listener, addr)).",
            "1) bind((\"127.0.0.1\", 0)).await? 2) local_addr()? 3) (listener, addr) 반환.",
        ],
        learned="TcpListener::bind와 local_addr로 포트 충돌 없는 로컬 테스트 서버를 만들 수 있고, accept가 연결을 기다린다는 것을 익혔다.",
        why="포트 0은 OS가 사용 가능한 임시 포트를 배정하라는 뜻이다. local_addr()은 실제로 배정된 주소를 반환하므로 클라이언트가 그 주소로 접속할 수 있다. accept는 클라이언트의 3-way handshake가 끝난 연결에 대해 TcpStream과 peer 주소를 준다.",
        compiler="TcpListener::bind는 ToSocketAddrs를 받으므로 튜플/문자열 모두 가능하다. accept().await의 결과는 io::Result<(TcpStream, SocketAddr)>다.",
        runtime="Tokio의 TcpListener는 non-blocking 소켓을 epoll/kqueue에 등록하고, accept할 연결이 없으면 Pending이 된다. 연결이 오면 I/O 드라이버가 태스크를 깨운다.",
        mistakes=["고정 포트(예: 8080)를 사용해 테스트가 충돌하게 하는 경우", "bind에 0을 넘기고 local_addr을 읽지 않아 포트 0으로 접속하려는 경우", "0.0.0.0에 바인딩해 테스트가 외부 인터페이스에 노출되는 경우"],
        real_world="로컬 테스트 서버, 마이크로서비스, 거래 시스템의 FIX/WebSocket 게이트웨이 모두 TcpListener에서 시작한다. 운영 환경에서는 설정된 포트를, 테스트에서는 0을 사용하는 것이 일반적이다.",
    ),
    ex(
        id="084", slug="tcp_client", title="TCP Client", difficulty="Intermediate", kind="Implementation", time_minutes=7,
        objective="TcpStream으로 로컬 서버에 접속해 서버가 보낸 데이터를 EOF까지 읽어 문자열로 반환한다.",
        theory="TcpStream::connect(addr).await는 서버에 연결을 맺는다. 서버가 데이터를 쓰고 연결을 닫으면 클라이언트의 read는 EOF(0바이트)를 받는다. read_to_end는 이 EOF까지 모든 바이트를 모은다. String::from_utf8_lossy를 사용하면 잘못된 UTF-8도 panic 없이 처리할 수 있다.",
        apis=["tokio::net::TcpStream", "TcpStream::connect", "AsyncReadExt::read_to_end", "String::from_utf8_lossy"],
        requirements=["addr에 TcpStream::connect로 접속하시오.", "서버가 연결을 닫을 때까지 모든 바이트를 읽으시오.", "UTF-8로 해석한 String을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        tests=["reads_full_banner", "reads_until_eof_across_writes", "empty_banner"],
        stub="""
use std::net::SocketAddr;
use tokio::io::AsyncReadExt;
use tokio::net::TcpStream;

pub async fn fetch_banner(addr: SocketAddr) -> std::io::Result<String> {
    todo!()
}
""",
        solution=r"""
use std::net::SocketAddr;
use tokio::io::AsyncReadExt;
use tokio::net::TcpStream;

pub async fn fetch_banner(addr: SocketAddr) -> std::io::Result<String> {
    let mut stream = TcpStream::connect(addr).await?;
    let mut bytes = Vec::new();
    stream.read_to_end(&mut bytes).await?;
    Ok(String::from_utf8_lossy(&bytes).into_owned())
}
""",
        wrong=r"""
use std::net::SocketAddr;
use tokio::io::AsyncReadExt;
use tokio::net::TcpStream;

pub async fn fetch_banner(addr: SocketAddr) -> std::io::Result<String> {
    // Wrong: reads only the first chunk (at most 4 bytes) instead of until EOF.
    let mut stream = TcpStream::connect(addr).await?;
    let mut buffer = [0u8; 4];
    let n = stream.read(&mut buffer).await?;
    Ok(String::from_utf8_lossy(&buffer[..n]).into_owned())
}
""",
        test=r"""
use exercise::fetch_banner;
use std::time::Duration;
use tokio::io::AsyncWriteExt;
use tokio::net::TcpListener;

async fn run_server<F, Fut>(serve: F) -> std::net::SocketAddr
where
    F: FnOnce(tokio::net::TcpStream) -> Fut + Send + 'static,
    Fut: std::future::Future<Output = ()> + Send + 'static,
{
    let listener = TcpListener::bind(("127.0.0.1", 0)).await.unwrap();
    let addr = listener.local_addr().unwrap();
    tokio::spawn(async move {
        let (stream, _) = listener.accept().await.unwrap();
        serve(stream).await;
    });
    addr
}

#[tokio::test]
async fn reads_full_banner() {
    let addr = run_server(|mut stream| async move {
        stream.write_all(b"TOKIO-EXCHANGE v1\n").await.unwrap();
        stream.shutdown().await.unwrap();
    })
    .await;
    let banner = tokio::time::timeout(Duration::from_secs(5), fetch_banner(addr))
        .await
        .expect("fetch_banner timed out")
        .unwrap();
    assert_eq!(banner, "TOKIO-EXCHANGE v1\n");
}

#[tokio::test]
async fn reads_until_eof_across_writes() {
    let addr = run_server(|mut stream| async move {
        for part in ["part1-", "part2-", "part3"] {
            stream.write_all(part.as_bytes()).await.unwrap();
            tokio::task::yield_now().await;
        }
        stream.shutdown().await.unwrap();
    })
    .await;
    let text = tokio::time::timeout(Duration::from_secs(5), fetch_banner(addr))
        .await
        .expect("fetch_banner timed out")
        .unwrap();
    assert_eq!(text, "part1-part2-part3");
}

#[tokio::test]
async fn empty_banner() {
    let addr = run_server(|mut stream| async move {
        stream.shutdown().await.unwrap();
    })
    .await;
    let text = tokio::time::timeout(Duration::from_secs(5), fetch_banner(addr))
        .await
        .expect("fetch_banner timed out")
        .unwrap();
    assert!(text.is_empty());
}
""",
        hints=[
            "TcpStream::connect(addr).await로 연결한 뒤 read_to_end로 EOF까지 모든 바이트를 읽는다. 읽은 바이트는 String::from_utf8_lossy로 변환한다.",
            "let mut stream = TcpStream::connect(addr).await?; let mut bytes = Vec::new(); stream.read_to_end(&mut bytes).await?; Ok(String::from_utf8_lossy(&bytes).into_owned())",
            "1) connect(addr).await? 2) bytes Vec 생성 3) read_to_end(&mut bytes).await? 4) from_utf8_lossy(&bytes).into_owned() 반환.",
        ],
        learned="TCP 클라이언트가 connect 후 read_to_end로 서버가 연결을 닫을 때까지 모든 데이터를 읽고, read 한 번이 전체 메시지를 보장하지 않는다는 것을 익혔다.",
        why="서버가 데이터를 쓰고 shutdown하면 클라이언트의 read_to_end가 데이터를 모두 읽은 뒤 EOF(0)를 받아 종료한다. read 한 번만 호출하면 일부만 받을 수 있으므로 EOF까지 반복 읽기가 필요하다.",
        compiler="TcpStream은 AsyncRead + AsyncWrite를 구현하므로 AsyncReadExt::read_to_end를 사용할 수 있다. from_utf8_lossy는 Cow<str>을 반환하므로 into_owned로 String을 만든다.",
        runtime="connect는 비동기로 TCP handshake를 수행한다. read_to_end는 데이터가 아직 없으면 Pending이 되고, 소켓에 데이터가 도착하거나 EOF가 오면 깨어난다.",
        mistakes=["read 한 번의 결과를 전체 메시지로 가정하는 경우", "서버가 연결을 닫지 않아 read_to_end가 영원히 기다리는 경우(프로토콜에 EOF 또는 프레이밍이 필요)", "from_utf8().unwrap()으로 잘못된 UTF-8에서 panic하는 경우"],
        real_world="REST/WebSocket 핸드셰이크, 거래소 로그인 배너, 프록시 프로토콜처럼 연결 초기 응답을 읽을 때 사용한다. 긴 연결에서는 read_to_end 대신 프레임 단위로 읽어야 한다(Exercise 087-088).",
    ),
    ex(
        id="085", slug="echo_server", title="Echo Server", difficulty="Intermediate", kind="Implementation", time_minutes=10,
        objective="TcpListener로 max_connections개의 연결을 순서대로 처리하며 받은 바이트를 그대로 되돌려주는 echo 서버를 구현한다.",
        theory="accept()로 연결을 얻고, TcpStream에서 read한 바이트를 그대로 write_all한다. read가 0을 반환하면 상대가 쓰기 방향을 닫은 것이므로 연결 처리를 끝낸다. 버퍼 크기(1024)보다 큰 데이터는 여러 번의 read/write로 나뉘어 처리된다. 이 문제는 연결을 하나씩 순차 처리해 동시성 없이 기본 I/O 루프에 집중한다.",
        apis=["TcpListener::accept", "AsyncReadExt::read", "AsyncWriteExt::write_all", "EOF(0 bytes)"],
        requirements=["max_connections번 listener.accept().await 하시오.", "각 연결에서 read한 바이트를 EOF(0)까지 반복해서 그대로 write_all하시오.", "모든 연결을 처리한 뒤 Ok(())를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "연결은 순차적으로 처리하시오(이 문제는 spawn을 사용하지 않는다)."],
        tests=["echoes_first_connection", "echoes_large_payload_on_second_connection", "zero_connections"],
        stub="""
use std::io;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

pub async fn serve_echo(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    todo!()
}
""",
        solution=r"""
use std::io;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

async fn echo_connection(mut stream: TcpStream) -> io::Result<()> {
    let mut buffer = [0u8; 1024];
    loop {
        let n = stream.read(&mut buffer).await?;
        if n == 0 {
            break;
        }
        stream.write_all(&buffer[..n]).await?;
    }
    Ok(())
}

pub async fn serve_echo(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    for _ in 0..max_connections {
        let (stream, _peer) = listener.accept().await?;
        echo_connection(stream).await?;
    }
    Ok(())
}
""",
        wrong=r"""
use std::io;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

pub async fn serve_echo(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    // Wrong: reads only one small chunk per connection and then closes it.
    for _ in 0..max_connections {
        let (mut stream, _) = listener.accept().await?;
        let mut buffer = [0u8; 16];
        let n = stream.read(&mut buffer).await?;
        if n > 0 {
            stream.write_all(&buffer[..n]).await?;
        }
        stream.shutdown().await?;
    }
    Ok(())
}
""",
        test=r"""
use exercise::serve_echo;
use std::time::Duration;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

async fn local_listener() -> (TcpListener, std::net::SocketAddr) {
    let listener = TcpListener::bind(("127.0.0.1", 0)).await.unwrap();
    let addr = listener.local_addr().unwrap();
    (listener, addr)
}

#[tokio::test]
async fn echoes_first_connection() {
    let (listener, addr) = local_listener().await;
    let server = tokio::spawn(serve_echo(listener, 1));
    let client = async {
        let mut stream = TcpStream::connect(addr).await.unwrap();
        stream.write_all(b"hello").await.unwrap();
        let mut buf = [0u8; 5];
        stream.read_exact(&mut buf).await.unwrap();
        stream.shutdown().await.unwrap();
        buf
    };
    let response = tokio::time::timeout(Duration::from_secs(5), client)
        .await
        .expect("client timed out");
    assert_eq!(&response, b"hello");
    tokio::time::timeout(Duration::from_secs(5), server)
        .await
        .expect("server timed out")
        .unwrap()
        .unwrap();
}

#[tokio::test]
async fn echoes_large_payload_on_second_connection() {
    let (listener, addr) = local_listener().await;
    let server = tokio::spawn(serve_echo(listener, 2));

    // First connection: short message.
    let mut first = TcpStream::connect(addr).await.unwrap();
    first.write_all(b"one").await.unwrap();
    let mut first_buf = [0u8; 3];
    first.read_exact(&mut first_buf).await.unwrap();
    assert_eq!(&first_buf, b"one");
    first.shutdown().await.unwrap();
    drop(first);

    // Second connection: 4096 bytes, larger than the server's 1024-byte buffer.
    let payload: Vec<u8> = (0..4096u32).map(|i| (i % 251) as u8).collect();
    let second = TcpStream::connect(addr).await.unwrap();
    let (mut read_half, mut write_half) = second.into_split();
    let write_payload = payload.clone();
    let ((), response) = tokio::time::timeout(Duration::from_secs(5), async {
        tokio::join!(
            async {
                write_half.write_all(&write_payload).await.unwrap();
                write_half.shutdown().await.unwrap();
            },
            async {
                let mut received = Vec::new();
                read_half.read_to_end(&mut received).await.unwrap();
                received
            }
        )
    })
    .await
    .expect("large echo timed out");
    assert_eq!(response, payload);

    tokio::time::timeout(Duration::from_secs(5), server)
        .await
        .expect("server timed out")
        .unwrap()
        .unwrap();
}

#[tokio::test]
async fn zero_connections() {
    let (listener, _addr) = local_listener().await;
    tokio::time::timeout(Duration::from_secs(2), serve_echo(listener, 0))
        .await
        .expect("serve_echo timed out")
        .unwrap();
}
""",
        hints=[
            "연결마다 read → write_all을 반복하는 루프를 만든다. read가 0을 반환하면 상대가 EOF를 보낸 것이므로 루프를 끝낸다.",
            "for _ in 0..max_connections { let (mut stream, _) = listener.accept().await?; let mut buf=[0u8;1024]; loop { let n=stream.read(&mut buf).await?; if n==0 { break; } stream.write_all(&buf[..n]).await?; } }",
            "1) max_connections번 accept 2) 각 스트림마다 버퍼 [0u8;1024] 3) loop: read → 0이면 break → write_all(&buf[..n]) 4) 모두 끝나면 Ok(()).",
        ],
        learned="TCP echo 서버의 기본 루프(read → write_all 반복, 0이면 EOF)를 구현하고 버퍼보다 큰 데이터가 여러 read/write로 나뉘어 전달되는 것을 확인했다.",
        why="클라이언트가 4096바이트를 보내면 서버는 1024바이트씩 여러 번 읽어 그대로 쓴다. 클라이언트는 echo를 읽으면서 동시에 쓰므로 버퍼가 차서 deadlock이 나지 않는다. 클라이언트가 shutdown으로 EOF를 보내면 서버 read가 0을 반환하고 연결 처리를 끝낸다.",
        compiler="read는 &mut [u8]을, write_all은 &[u8]을 받는다. buffer의 가변 빌림과 읽은 길이 n만큼의 불변 빌림이 순차적으로 일어나므로 borrow 충돌이 없다.",
        runtime="각 read/write는 non-blocking 소켓에서 준비되지 않으면 Pending이 된다. 순차 서버이므로 첫 연결이 EOF를 보내기 전까지 다음 accept는 진행되지 않는다. 동시 처리는 Exercise 086에서 다룬다.",
        mistakes=["read 결과 n을 무시하고 buffer 전체를 write하는 경우", "read가 0일 때 break하지 않아 busy loop를 도는 경우", "연결을 순차 처리하면서 클라이언트가 연결을 닫지 않으면 다음 accept가 영원히 지연되는 것을 모르는 경우"],
        real_world="프로토콜 디버깅용 echo 서버, TCP 연결 상태 점검, 백프레셔 테스트에 사용한다. 실제 서버는 연결마다 태스크를 spawn하거나 accept 루프와 처리를 분리한다.",
    ),
    ex(
        id="086", slug="multiple_connections", title="Multiple Connections", difficulty="Advanced", kind="Implementation", time_minutes=12,
        objective="연결마다 태스크를 spawn해 한 연결이 열려 있어도 다른 클라이언트의 요청을 동시에 처리하는 echo 서버를 구현한다.",
        theory="순차 echo 서버는 첫 연결이 닫힐 때까지 다음 연결을 처리하지 못한다. 연결마다 tokio::spawn으로 태스크를 만들면 accept 루프가 곧바로 다음 연결을 받을 수 있다. 각 태스크는 자기 TcpStream을 소유하고 독립적으로 echo 루프를 실행한다. 마지막에 JoinHandle들을 await해 모든 연결 처리가 끝났는지 확인한다.",
        apis=["tokio::spawn per connection", "TcpListener::accept", "JoinHandle::await", "non-blocking accept loop"],
        requirements=["max_connections번 연결을 accept하면서 각 연결을 tokio::spawn으로 처리하시오.", "각 연결 태스크는 EOF까지 받은 바이트를 그대로 되돌려주시오.", "모든 연결 태스크가 끝날 때까지 기다린 뒤 결과를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "한 연결의 처리 루프가 accept 루프를 막지 않아야 하시오."],
        tests=["serves_concurrent_connections", "two_clients_get_independent_echoes", "zero_connections_returns_immediately"],
        stub="""
use std::io;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::TcpListener;

pub async fn serve_echo_concurrent(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    todo!()
}
""",
        solution=r"""
use std::io;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

async fn echo_connection(mut stream: TcpStream) -> io::Result<()> {
    let mut buffer = [0u8; 1024];
    loop {
        let n = stream.read(&mut buffer).await?;
        if n == 0 {
            break;
        }
        stream.write_all(&buffer[..n]).await?;
    }
    Ok(())
}

pub async fn serve_echo_concurrent(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    let mut handles = Vec::with_capacity(max_connections);
    for _ in 0..max_connections {
        let (stream, _peer) = listener.accept().await?;
        handles.push(tokio::spawn(echo_connection(stream)));
    }
    for handle in handles {
        handle
            .await
            .map_err(|e| io::Error::new(io::ErrorKind::Other, e))??;
    }
    Ok(())
}
""",
        wrong=r"""
use std::io;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

pub async fn serve_echo_concurrent(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    // Wrong: handles connections sequentially, so a client that keeps its
    // connection open blocks every other client.
    for _ in 0..max_connections {
        let (mut stream, _) = listener.accept().await?;
        let mut buffer = [0u8; 1024];
        loop {
            let n = stream.read(&mut buffer).await?;
            if n == 0 {
                break;
            }
            stream.write_all(&buffer[..n]).await?;
        }
    }
    Ok(())
}
""",
        test=r"""
use exercise::serve_echo_concurrent;
use std::time::Duration;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};
use tokio::time::timeout;

async fn local_listener() -> (TcpListener, std::net::SocketAddr) {
    let listener = TcpListener::bind(("127.0.0.1", 0)).await.unwrap();
    let addr = listener.local_addr().unwrap();
    (listener, addr)
}

#[tokio::test]
async fn serves_concurrent_connections() {
    let (listener, addr) = local_listener().await;
    let server = tokio::spawn(serve_echo_concurrent(listener, 2));

    // Client A stays open and idle after one echo.
    let mut client_a = TcpStream::connect(addr).await.unwrap();
    client_a.write_all(b"hold").await.unwrap();
    let mut hold_reply = [0u8; 4];
    timeout(Duration::from_secs(5), client_a.read_exact(&mut hold_reply))
        .await
        .expect("first client echo timed out")
        .unwrap();
    assert_eq!(&hold_reply, b"hold");

    // While A is still open, client B must still get an echo promptly.
    let mut client_b = TcpStream::connect(addr).await.unwrap();
    client_b.write_all(b"ping").await.unwrap();
    let mut ping_reply = [0u8; 4];
    timeout(Duration::from_secs(2), client_b.read_exact(&mut ping_reply))
        .await
        .expect("second client was blocked by the first open connection")
        .unwrap();
    assert_eq!(&ping_reply, b"ping");

    client_a.shutdown().await.unwrap();
    client_b.shutdown().await.unwrap();
    drop(client_a);
    drop(client_b);

    timeout(Duration::from_secs(5), server)
        .await
        .expect("server did not finish")
        .unwrap()
        .unwrap();
}

#[tokio::test]
async fn two_clients_get_independent_echoes() {
    let (listener, addr) = local_listener().await;
    let server = tokio::spawn(serve_echo_concurrent(listener, 2));

    async fn roundtrip(addr: std::net::SocketAddr, message: &'static [u8]) -> Vec<u8> {
        let mut stream = TcpStream::connect(addr).await.unwrap();
        stream.write_all(message).await.unwrap();
        let mut reply = vec![0u8; message.len()];
        stream.read_exact(&mut reply).await.unwrap();
        stream.shutdown().await.unwrap();
        reply
    }

    let (a, b) = timeout(Duration::from_secs(5), async {
        tokio::join!(roundtrip(addr, b"alpha"), roundtrip(addr, b"bravo"))
    })
    .await
    .expect("clients timed out");
    assert_eq!(a, b"alpha");
    assert_eq!(b, b"bravo");

    timeout(Duration::from_secs(5), server)
        .await
        .expect("server did not finish")
        .unwrap()
        .unwrap();
}

#[tokio::test]
async fn zero_connections_returns_immediately() {
    let (listener, _addr) = local_listener().await;
    timeout(Duration::from_secs(2), serve_echo_concurrent(listener, 0))
        .await
        .expect("serve_echo_concurrent timed out")
        .unwrap();
}
""",
        hints=[
            "accept 루프에서 각 TcpStream을 tokio::spawn 태스크로 넘겨 echo 루프를 실행하게 한다. JoinHandle을 Vec에 모아 마지막에 await한다.",
            "for _ in 0..max_connections { let (stream, _) = listener.accept().await?; handles.push(tokio::spawn(echo_connection(stream))); } 그다음 handles를 await하며 JoinError를 io::Error로 변환한다.",
            "1) handles Vec 2) max_connections번 accept 후 spawn(echo_connection(stream)) 3) handles를 await해 오류 전파 4) Ok(()).",
        ],
        learned="연결마다 태스크를 spawn하면 accept 루프가 막히지 않아 열린 연결이 다른 클라이언트를 차단하지 않는다는 것을 익혔다.",
        why="서버가 첫 연결을 accept해 태스크로 넘기고 즉시 다음 accept로 돌아간다. 클라이언트 A가 열려 있어도 B의 연결이 accept되어 별도 태스크에서 echo된다. 각 태스크는 자기 TcpStream만 소유하므로 서로 간섭하지 않는다.",
        compiler="TcpStream은 Send + 'static이므로 tokio::spawn에 넘길 수 있다. JoinHandle<io::Result<()>>의 await 결과는 Result<io::Result<()>, JoinError>이므로 map_err와 ??로 두 단계를 처리한다.",
        runtime="각 연결 태스크는 독립적으로 스케줄된다. 한 태스크가 read에서 Pending이어도 다른 태스크와 accept 루프가 계속 실행된다. 연결 수가 많아지면 Semaphore로 동시 연결 수를 제한하는 것을 고려해야 한다.",
        mistakes=["accept한 연결을 spawn하지 않고 루프 안에서 직접 처리해 다른 연결을 막는 경우", "spawn한 JoinHandle을 모두 await하지 않아 서버 함수가 조기 반환하는 경우", "연결 수 제한 없이 무한히 spawn해 fd/메모리를 소진하는 경우"],
        real_world="모든 TCP 서버(HTTP, WebSocket, FIX, 거래 시스템 게이트웨이)의 기본 구조가 accept + spawn per connection이다. 실제 서버에서는 여기에 연결 수 제한(Semaphore), 타임아웃, graceful shutdown을 추가한다.",
    ),
    ex(
        id="087", slug="framing_partial_read", title="Framing과 Partial Read", difficulty="Advanced", kind="Implementation", time_minutes=12,
        objective="AsyncBufRead에서 newline-delimited 메시지를 읽어 partial read와 여러 줄이 섞인 청크를 정확히 처리한다.",
        theory="TCP는 바이트 스트림이므로 한 번의 read가 한 메시지와 일치하지 않는다. newline-delimited framing은 '\n'을 메시지 경계로 삼는다. AsyncBufReadExt::read_line은 버퍼에 데이터를 채워가며 '\n'이 나올 때까지 한 줄을 읽고, EOF에서는 마지막 개행 없는 줄도 반환한다. 반환된 줄 끝의 '\n'(및 '\r')을 제거해야 메시지 내용만 남는다. BufReader를 사용하면 내부 버퍼가 여러 read를 대신 처리해 준다.",
        apis=["tokio::io::AsyncBufRead", "tokio::io::AsyncBufReadExt::read_line", "tokio::io::BufReader", "tokio::io::duplex"],
        requirements=["read_lines<R: AsyncBufRead + Unpin>(mut reader: R) -> io::Result<Vec<String>>를 구현하시오.", "EOF까지 read_line으로 한 줄씩 읽으시오.", "각 줄 끝의 개행 문자(LF)와 바로 앞의 캐리지 리턴(CR)을 제거하시오.", "빈 줄은 빈 문자열로 보존하고, EOF의 개행 없는 마지막 줄도 포함하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        tests=["reads_lines_split_across_chunks", "handles_empty_and_blank_lines", "long_line_split_across_many_chunks"],
        stub="""
use std::io;
use tokio::io::{AsyncBufRead, AsyncBufReadExt};

pub async fn read_lines<R: AsyncBufRead + Unpin>(mut reader: R) -> io::Result<Vec<String>> {
    todo!()
}
""",
        solution=r"""
use std::io;
use tokio::io::{AsyncBufRead, AsyncBufReadExt};

pub async fn read_lines<R: AsyncBufRead + Unpin>(mut reader: R) -> io::Result<Vec<String>> {
    let mut lines = Vec::new();
    loop {
        let mut line = String::new();
        let bytes_read = reader.read_line(&mut line).await?;
        if bytes_read == 0 {
            break;
        }
        if line.ends_with('\n') {
            line.pop();
            if line.ends_with('\r') {
                line.pop();
            }
        }
        lines.push(line);
    }
    Ok(lines)
}
""",
        wrong=r"""
use std::io;
use tokio::io::{AsyncBufRead, AsyncBufReadExt, AsyncReadExt};

pub async fn read_lines<R: AsyncBufRead + Unpin>(mut reader: R) -> io::Result<Vec<String>> {
    // Wrong: reads the whole stream and splits on '\n', producing a trailing empty
    // line when the input ends with a newline.
    let mut content = String::new();
    reader.read_to_string(&mut content).await?;
    Ok(content
        .split('\n')
        .map(|line| line.trim_end_matches('\r').to_string())
        .collect())
}
""",
        test=r"""
use exercise::read_lines;
use std::io;
use tokio::io::{AsyncWriteExt, BufReader};
use tokio::time::{timeout, Duration};

async fn read_chunks(chunks: Vec<Vec<u8>>) -> io::Result<Vec<String>> {
    let (mut writer, reader) = tokio::io::duplex(8);
    let producer = tokio::spawn(async move {
        for chunk in chunks {
            writer.write_all(&chunk).await.unwrap();
            writer.flush().await.unwrap();
            tokio::task::yield_now().await;
        }
        writer.shutdown().await.unwrap();
    });
    let result = read_lines(BufReader::new(reader)).await;
    producer.await.unwrap();
    result
}

#[tokio::test(start_paused = true)]
async fn reads_lines_split_across_chunks() {
    let chunks = vec![b"hel".to_vec(), b"lo\nwo".to_vec(), b"rld\nlast\n".to_vec()];
    let lines = timeout(Duration::from_secs(5), read_chunks(chunks))
        .await
        .expect("read_lines timed out")
        .unwrap();
    assert_eq!(lines, vec!["hello", "world", "last"]);
}

#[tokio::test(start_paused = true)]
async fn handles_empty_and_blank_lines() {
    let empty = timeout(Duration::from_secs(5), read_chunks(vec![Vec::new()]))
        .await
        .expect("read_lines timed out")
        .unwrap();
    assert!(empty.is_empty());

    let lines = timeout(
        Duration::from_secs(5),
        read_chunks(vec![b"a\n\nb\n".to_vec(), b"c\r\nd".to_vec()]),
    )
    .await
    .expect("read_lines timed out")
    .unwrap();
    assert_eq!(lines, vec!["a", "", "b", "c", "d"]);
}

#[tokio::test(start_paused = true)]
async fn long_line_split_across_many_chunks() {
    let line: String = "0123456789".repeat(20); // 200 chars
    let mut full = line.clone().into_bytes();
    full.push(b'\n');
    let chunks: Vec<Vec<u8>> = full.chunks(7).map(|chunk| chunk.to_vec()).collect();
    let lines = timeout(Duration::from_secs(5), read_chunks(chunks))
        .await
        .expect("read_lines timed out")
        .unwrap();
    assert_eq!(lines, vec![line]);
}
""",
        hints=[
            "AsyncBufReadExt::read_line은 내부 버퍼에서 '\n'까지 한 줄을 읽어 String에 append한다. 반환값은 읽은 바이트 수이며 0이면 EOF다.",
            "loop { let mut line=String::new(); let n=reader.read_line(&mut line).await?; if n==0 { break; } line 끝의 '\\n'과 '\\r' 제거 후 lines.push(line); }",
            "1) lines Vec 2) loop에서 read_line 3) n==0이면 break 4) 끝 '\n' pop, 이어서 '\r' pop 5) push 6) Ok(lines).",
        ],
        learned="read_line과 BufReader가 partial read를 처리해 한 줄씩 메시지를 복원하며, 줄 끝 구분자를 제거하고 EOF 마지막 줄을 포함하는 규칙을 구현했다.",
        why="BufReader가 내부 버퍼로 조각난 청크를 모아 '\n'을 찾을 때까지 read_line을 완성한다. Input이 '\\n'으로 끝나면 read_line은 그 줄을 반환한 뒤 다음 호출에서 0을 반환하므로 빈 줄이 추가되지 않는다. 빈 줄 '\\n'은 bytes_read=1로 빈 문자열이 된다.",
        compiler="R: AsyncBufRead + Unpin이면 read_line을 호출할 수 있다. read_line은 &mut String에 데이터를 append하므로 매 줄 새 String을 만든다. 반환 타입은 io::Result<usize>다.",
        runtime="read_line은 내부 버퍼에 데이터가 없으면 Pending이 되고, 청크가 도착할 때마다 이어 붙인다. '\n'을 찾으면 그 지점까지 반환하고 나머지는 버퍼에 남겨 다음 호출에 사용한다.",
        mistakes=["read_to_string 후 split('\\n')을 사용해 마지막 개행 뒤 빈 문자열이 생기는 경우", "한 번의 read 결과를 한 줄로 가정하는 경우", "read_line이 반환한 줄에서 '\n'을 제거하지 않아 비교가 실패하는 경우", "CRLF의 '\r'을 제거하지 않는 경우"],
        real_world="Redis RESP의 inline command, 간단한 로그/CSV 스트림, FIX가 아닌 newline 기반 텍스트 프로토콜에서 사용한다. 바이너리 프로토콜에는 length-prefix framing이 더 적합하다(Exercise 088).",
    ),
    ex(
        id="088", slug="length_prefixed_protocol", title="Length-prefixed Protocol", difficulty="Advanced", kind="Mini Project", time_minutes=16,
        objective="4바이트 big-endian 길이 + payload 형식의 프레임을 쓰고 읽는 write_frame/read_frame을 구현하고, partial read와 잘린 프레임을 처리한다.",
        theory="Length-prefixed framing은 각 메시지 앞에 payload 길이를 고정 크기(여기서는 u32 big-endian)로 붙여 경계를 명시한다. 수신 측은 먼저 4바이트 헤더를 read_exact로 읽고, 길이만큼 payload를 read_exact로 읽는다. read_exact는 데이터가 조금씩 도착해도 전부 채워질 때까지 반복 읽는다. 깨끗한 EOF(첫 바이트를 읽기 전에 0)는 Ok(None)으로, 헤더나 payload가 중간에 끊긴 경우는 UnexpectedEof 오류로 구분해야 한다. 쓰기는 길이를 big-endian으로 인코딩해 두 write_all로 나누어 보낸다.",
        apis=["AsyncReadExt::read", "AsyncReadExt::read_exact", "AsyncWriteExt::write_all", "u32::to_be_bytes", "u32::from_be_bytes"],
        requirements=["write_frame은 payload 길이를 u32 big-endian 4바이트로 쓴 뒤 payload를 쓰고 flush하시오.", "read_frame은 첫 바이트를 read로 읽어 0이면 Ok(None)을 반환하시오.", "첫 바이트를 읽었다면 나머지 3바이트 헤더와 payload를 read_exact로 읽어 Ok(Some(payload))를 반환하시오.", "헤더나 payload가 중간에 끝나면 io::Error(UnexpectedEof)를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "길이 인코딩은 big-endian(u32::to_be_bytes)을 사용하시오."],
        tests=["encodes_big_endian_length_prefix", "writes_and_reads_multiple_frames", "handles_partial_reads", "detects_truncated_frames"],
        stub="""
use std::io;
use tokio::io::{AsyncRead, AsyncReadExt, AsyncWrite, AsyncWriteExt};

pub async fn write_frame<W: AsyncWrite + Unpin>(writer: &mut W, payload: &[u8]) -> io::Result<()> {
    let _ = (writer, payload);
    todo!()
}

pub async fn read_frame<R: AsyncRead + Unpin>(reader: &mut R) -> io::Result<Option<Vec<u8>>> {
    let _ = reader;
    todo!()
}
""",
        solution=r"""
use std::io;
use tokio::io::{AsyncRead, AsyncReadExt, AsyncWrite, AsyncWriteExt};

pub async fn write_frame<W: AsyncWrite + Unpin>(writer: &mut W, payload: &[u8]) -> io::Result<()> {
    let length = u32::try_from(payload.len())
        .map_err(|_| io::Error::new(io::ErrorKind::InvalidInput, "payload too large"))?;
    writer.write_all(&length.to_be_bytes()).await?;
    writer.write_all(payload).await?;
    writer.flush().await
}

pub async fn read_frame<R: AsyncRead + Unpin>(reader: &mut R) -> io::Result<Option<Vec<u8>>> {
    let mut header = [0u8; 4];
    let first = reader.read(&mut header[..1]).await?;
    if first == 0 {
        return Ok(None);
    }
    // The first byte was present, so any EOF from here on is a truncated frame.
    reader.read_exact(&mut header[1..]).await?;
    let length = u32::from_be_bytes(header) as usize;
    let mut payload = vec![0u8; length];
    reader.read_exact(&mut payload).await?;
    Ok(Some(payload))
}
""",
        wrong=r"""
use std::io;
use tokio::io::{AsyncRead, AsyncReadExt, AsyncWrite, AsyncWriteExt};

pub async fn write_frame<W: AsyncWrite + Unpin>(writer: &mut W, payload: &[u8]) -> io::Result<()> {
    // Wrong: encodes the length in little-endian, which peers using big-endian
    // (the usual network byte order) will misinterpret.
    let length = u32::try_from(payload.len())
        .map_err(|_| io::Error::new(io::ErrorKind::InvalidInput, "payload too large"))?;
    writer.write_all(&length.to_le_bytes()).await?;
    writer.write_all(payload).await?;
    writer.flush().await
}

pub async fn read_frame<R: AsyncRead + Unpin>(reader: &mut R) -> io::Result<Option<Vec<u8>>> {
    let mut header = [0u8; 4];
    let first = reader.read(&mut header[..1]).await?;
    if first == 0 {
        return Ok(None);
    }
    reader.read_exact(&mut header[1..]).await?;
    let length = u32::from_le_bytes(header) as usize;
    let mut payload = vec![0u8; length];
    reader.read_exact(&mut payload).await?;
    Ok(Some(payload))
}
""",
        test=r"""
use exercise::{read_frame, write_frame};
use std::io::Cursor;
use std::time::Duration;
use tokio::io::{AsyncWriteExt};
use tokio::time::timeout;

#[tokio::test(start_paused = true)]
async fn encodes_big_endian_length_prefix() {
    let mut cursor = Cursor::new(Vec::new());
    write_frame(&mut cursor, b"abc").await.unwrap();
    assert_eq!(cursor.into_inner(), vec![0, 0, 0, 3, b'a', b'b', b'c']);

    let mut cursor = Cursor::new(Vec::new());
    write_frame(&mut cursor, b"").await.unwrap();
    assert_eq!(cursor.into_inner(), vec![0, 0, 0, 0]);
}

#[tokio::test(start_paused = true)]
async fn writes_and_reads_multiple_frames() {
    let payloads: Vec<Vec<u8>> = vec![
        Vec::new(),
        b"abc".to_vec(),
        (0..5000u32).map(|i| (i % 251) as u8).collect(),
    ];
    let mut wire = Cursor::new(Vec::new());
    for payload in &payloads {
        write_frame(&mut wire, payload).await.unwrap();
    }
    let bytes = wire.into_inner();
    assert_eq!(&bytes[..4], &[0, 0, 0, 0]);
    assert_eq!(&bytes[4..8], &[0, 0, 0, 3]);

    let mut reader = Cursor::new(bytes);
    let mut received = Vec::new();
    while let Some(payload) = read_frame(&mut reader).await.unwrap() {
        received.push(payload);
    }
    assert_eq!(received, payloads);
}

#[tokio::test(start_paused = true)]
async fn handles_partial_reads() {
    let mut cursor = Cursor::new(Vec::new());
    write_frame(&mut cursor, b"hello-world").await.unwrap();
    let wire = cursor.into_inner();
    assert_eq!(wire.len(), 4 + 11);

    let (mut writer, mut reader) = tokio::io::duplex(8);
    let writer_task = tokio::spawn(async move {
        for chunk in wire.chunks(3) {
            writer.write_all(chunk).await.unwrap();
            tokio::task::yield_now().await;
        }
        writer.shutdown().await.unwrap();
    });
    let frame = timeout(Duration::from_secs(2), read_frame(&mut reader))
        .await
        .expect("read_frame timed out")
        .unwrap();
    assert_eq!(frame, Some(b"hello-world".to_vec()));
    let eof = timeout(Duration::from_secs(2), read_frame(&mut reader))
        .await
        .expect("read_frame timed out")
        .unwrap();
    assert_eq!(eof, None);
    writer_task.await.unwrap();
}

#[tokio::test(start_paused = true)]
async fn detects_truncated_frames() {
    // Clean EOF: no bytes at all.
    let mut empty = Cursor::new(Vec::new());
    assert_eq!(read_frame(&mut empty).await.unwrap(), None);

    // Truncated header: only two bytes.
    let mut short_header = Cursor::new(vec![0u8, 0]);
    let err = read_frame(&mut short_header).await.unwrap_err();
    assert_eq!(err.kind(), std::io::ErrorKind::UnexpectedEof);

    // Truncated payload: length says 5, only 2 payload bytes follow.
    let mut short_payload = Cursor::new(vec![0u8, 0, 0, 5, 1, 2]);
    let err = read_frame(&mut short_payload).await.unwrap_err();
    assert_eq!(err.kind(), std::io::ErrorKind::UnexpectedEof);
}
""",
        hints=[
            "write_frame은 payload.len()을 u32로 바꿔 to_be_bytes로 4바이트 헤더를 쓰고 payload를 쓴 뒤 flush한다. read_frame은 먼저 1바이트를 읽어 0이면 EOF로 Ok(None), 아니면 나머지 헤더 3바이트와 payload를 read_exact로 읽는다.",
            "let mut header=[0u8;4]; let first=reader.read(&mut header[..1]).await?; if first==0 { return Ok(None); } reader.read_exact(&mut header[1..]).await?; let len=u32::from_be_bytes(header) as usize; let mut payload=vec![0u8;len]; reader.read_exact(&mut payload).await?; Ok(Some(payload))",
            "1) write_frame: len → to_be_bytes write_all → payload write_all → flush 2) read_frame: 첫 바이트 read, 0이면 None 3) 나머지 헤더 read_exact 4) from_be_bytes 5) payload vec 할당 후 read_exact 6) Some(payload).",
        ],
        learned="length-prefixed framing이 바이트 스트림 위에 메시지 경계를 만들며, read_exact로 partial read를 처리하고 EOF와 truncated frame을 구분해야 한다는 것을 익혔다.",
        why="헤더 4바이트는 big-endian u32 길이를 담고, read_exact는 청크가 3바이트씩 들어와도 4바이트/길이만큼 다 채워질 때까지 반복 읽는다. 첫 바이트를 read로 분리해 0이면 깨끗한 EOF(None), 1~3바이트만 오면 read_exact가 UnexpectedEof를 내 truncated header가 검출된다. payload도 같은 방식으로 잘림을 검출한다.",
        compiler="write_frame/read_frame은 AsyncWrite/AsyncRead + Unpin 제네릭이므로 Cursor, DuplexStream, TcpStream 모두에서 동작한다. Cursor<Vec<u8>>는 AsyncWrite를, Cursor<Vec<u8>>/Cursor<&[u8]>는 AsyncRead를 구현한다.",
        runtime="read_exact는 내부 버퍼에 남은 데이터를 먼저 소비하고, 부족하면 read를 반복한다. 데이터가 없으면 Pending이 되어 다른 태스크가 실행된다. flush는 버퍼가 있는 writer(예: BufWriter)에서도 데이터를 밀어내도록 보장한다.",
        mistakes=["u32 길이를 little-endian/native-endian으로 인코딩해 프로토콜 호환성을 깨는 경우", "read_exact 대신 read 한 번으로 헤더/payload를 읽으려는 경우", "모든 UnexpectedEof를 깨끗한 EOF(None)로 처리해 잘린 프레임을 놓치는 경우", "길이를 신뢰해 비정상적으로 큰 Vec을 할당하는 경우(실무에서는 최대 길이 제한을 둔다)"],
        real_world="FIX/FAST, WebSocket payload length, protobuf/gRPC 메시지 프레이밍, 거래소 바이너리 프로토콜 등 대부분의 바이너리 프로토콜이 길이 접두사 방식을 사용한다. tokio_util::codec::LengthDelimitedCodec이 이 패턴을 일반화해 제공한다.",
    ),
]
