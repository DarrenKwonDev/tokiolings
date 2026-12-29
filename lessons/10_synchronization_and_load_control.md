# Chapter 10. Synchronization and Load Control

비동기 시스템에서도 동시에 실행되는 작업 수와 대기하는 작업 수를 제한해야 한다. 제한이 없으면 느린 의존성 하나가 수천 개의 태스크와 메모리를 잡아먹는다. Tokio는 이를 위한 동기화 도구로 `Semaphore`, `Barrier`, `Notify`를 제공한다.

- `Semaphore`: permit 개수만큼 동시에 진행하게 한다. acquire().await로 permit을 얻고 drop으로 반납한다.
- `Barrier`: N개의 태스크가 모두 도착할 때까지 서로를 기다리게 한다.
- `Notify`: 상태를 저장하지 않고 태스크 하나/전체를 깨우는 가벼운 알림. `notify_one`은 permit을 저장하지만 `notify_waiters`는 저장하지 않는다.

이 챕터의 마지막 두 문제에서는 bounded queue와 worker pool을 만들고, 큐가 가득 찼을 때의 과부하 정책(대기 대신 즉시 거부)과 작업 타임아웃을 명시적으로 구현한다.

## 학습 목표

- Semaphore의 permit 획득/반납으로 동시 실행 수를 제한한다.
- Semaphore가 없을 때와 있을 때의 최대 동시 실행 수와 가상 경과 시간을 비교한다.
- Barrier로 모든 워커가 도착한 뒤에만 다음 단계로 진행하게 한다.
- Notify의 permit 저장 의미와 notify_one/notify_waiters 차이를 이해한다.
- bounded job queue와 고정 worker pool을 구성하고, 큐 포화 시 Rejected 정책을 구현한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 076 | Semaphore | Intermediate | Implementation | 5분 |
| 077 | 동시 실행 개수 제한 | Intermediate | Implementation | 10분 |
| 078 | Barrier | Intermediate | Behavioral Experiment | 8분 |
| 079 | Notify | Intermediate | Behavioral Experiment | 6분 |
| 080 | Bounded Worker Pool | Advanced | Mini Project | 15분 |
| 081 | 과부하 처리 및 오류 정책 | Advanced | Mini Project | 18분 |

## 참고

Semaphore::acquire_owned()는 OwnedSemaphorePermit를 반환해 태스크로 move할 수 있다. permit은 drop될 때 자동으로 반납된다.

## 공식 문서

- [tokio::sync::Semaphore](https://docs.rs/tokio/latest/tokio/sync/struct.Semaphore.html)
- [tokio::sync::Barrier](https://docs.rs/tokio/latest/tokio/sync/struct.Barrier.html)
- [tokio::sync::Notify](https://docs.rs/tokio/latest/tokio/sync/struct.Notify.html)
