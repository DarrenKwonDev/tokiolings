# Chapter 09. Select and Cancellation

Tokio에서 Future를 중단하는 기본 메커니즘은 **drop**이다. `select!`에서 선택되지 않은 branch의 Future는 drop되고, `timeout`은 시간이 지나면 안쪽 Future를 drop하며, `JoinHandle::abort()`는 태스크가 다음 poll 지점에서 중단되도록 표시한다. 별도의 강제 중단 신호를 주입하는 것이 아니라 Future를 더 이상 poll하지 않음으로써 취소가 일어난다는 점이 중요하다.

따라서 "취소해도 안전한가(cancellation safety)"는 API마다 다르다. `mpsc::Receiver::recv`처럼 취소해도 메시지를 잃지 않는 연산이 있는 반면, `read_exact`처럼 일부 데이터를 읽은 뒤 취소되면 그 진행 상황을 잃는 연산도 있다. `CancellationToken`은 여러 태스크에 cooperative shutdown 신호를 전파하는 데 사용한다. Graceful shutdown은 새 작업을 받지 않고, 이미 큐에 들어온 작업은 모두 처리한 뒤 종료하는 것이다.

## 학습 목표

- select!로 먼저 완료되는 Future를 기다리고, 선택되지 않은 Future가 drop됨을 이해한다.
- timeout으로 작업 시간을 제한하고 Err로 변환한다.
- Future를 drop하면 await 지점에서 취소된다는 것을 관찰한다.
- JoinHandle::abort와 JoinError::is_cancelled를 사용한다.
- 주요 Tokio 연산의 cancellation safety를 구분한다.
- CancellationToken으로 협력적 취소를 전파하고, 큐에 남은 작업을 drain하는 graceful shutdown을 구현한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 068 | tokio::select! | Intermediate | Implementation | 6분 |
| 069 | 여러 채널 동시 대기 | Intermediate | Implementation | 8분 |
| 070 | Timeout | Intermediate | Implementation | 6분 |
| 071 | Future Cancellation | Intermediate | Behavioral Experiment | 7분 |
| 072 | JoinHandle::abort | Intermediate | Behavioral Experiment | 7분 |
| 073 | Cancellation Safety | Advanced | Prediction | 8분 |
| 074 | CancellationToken | Intermediate | Implementation | 9분 |
| 075 | Graceful Shutdown | Advanced | Mini Project | 15분 |

## 참고

테스트는 paused 시간과 timeout을 사용해 취소가 예상 시점에 일어나는지 확인한다. select!의 동률(tie)은 무작위로 선택되므로 테스트에서 동률을 피하거나 biased를 명시한다.

## 공식 문서

- [tokio::select!](https://docs.rs/tokio/latest/tokio/macro.select.html)
- [tokio::time::timeout](https://docs.rs/tokio/latest/tokio/time/fn.timeout.html)
- [Tokio Tutorial - Select](https://tokio.rs/tokio/tutorial/select)
- [Tokio Tutorial - Graceful Shutdown](https://tokio.rs/tokio/tutorial/graceful-shutdown)
- [tokio_util::sync::CancellationToken](https://docs.rs/tokio-util/latest/tokio_util/sync/struct.CancellationToken.html)
