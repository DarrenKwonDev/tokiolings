# Chapter 11. Async I/O

Tokio의 I/O는 `AsyncRead`/`AsyncWrite` 트레이트와 `TcpListener`/`TcpStream`을 중심으로 구성된다. `read().await`는 데이터가 준비되지 않았을 때 스레드를 막지 않고 Pending을 반환한다. 테스트에서는 `tokio::io::duplex`로 메모리 안 파이프를 만들어 실제 네트워크 없이 partial read/write와 프레이밍을 결정적으로 검증한다.

TCP 테스트는 항상 `127.0.0.1:0`으로 바인딩해 OS가 빈 포트를 배정하게 한다. 고정 포트를 사용하지 않으므로 테스트가 병렬로 실행되어도 포트 충돌이 없다. 모든 네트워크 테스트에는 timeout을 적용해 서버/클라이언트 버그가 무한 대기로 이어지지 않게 한다.

프레이밍(framing)은 바이트 스트림 위에 메시지 경계를 만드는 일이다. TCP는 메시지 경계를 보존하지 않으므로 "한 번의 read == 한 메시지"가 아니다. newline-delimited framing과 length-prefixed framing을 직접 구현하며 `read_exact`가 부분 읽기를 처리하는 방식을 익힌다.

## 학습 목표

- AsyncReadExt/AsyncWriteExt로 바이트 스트림을 읽고 쓰고, duplex로 deadlock 없는 양방향 통신을 구성한다.
- TcpListener를 127.0.0.1:0에 바인딩하고 accept/connect를 수행한다.
- 연결마다 태스크를 spawn해 여러 클라이언트를 동시에 처리한다.
- partial read를 처리하는 newline 기반 프레이밍을 구현한다.
- length-prefixed 프레이밍으로 메시지 경계를 보존하는 프로토콜을 구현한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 082 | AsyncRead / AsyncWrite | Intermediate | Implementation | 8분 |
| 083 | TCP Listener | Intermediate | Implementation | 6분 |
| 084 | TCP Client | Intermediate | Implementation | 7분 |
| 085 | Echo Server | Intermediate | Implementation | 10분 |
| 086 | Multiple Connections | Advanced | Implementation | 12분 |
| 087 | Framing과 Partial Read | Advanced | Implementation | 12분 |
| 088 | Length-prefixed Protocol | Advanced | Mini Project | 16분 |

## 참고

모든 API는 io::Result를 사용하고 테스트는 localhost에서만 동작한다. 외부 인터넷이나 실제 거래소 API에는 접속하지 않는다.

## 공식 문서

- [tokio::io - AsyncRead / AsyncWrite](https://docs.rs/tokio/latest/tokio/io/index.html)
- [tokio::net::TcpListener](https://docs.rs/tokio/latest/tokio/net/struct.TcpListener.html)
- [tokio::net::TcpStream](https://docs.rs/tokio/latest/tokio/net/struct.TcpStream.html)
- [Tokio Tutorial - I/O](https://tokio.rs/tokio/tutorial/io)
- [Tokio Tutorial - Framing](https://tokio.rs/tokio/tutorial/framing)
