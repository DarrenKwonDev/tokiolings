//! Exercise 081 - Graceful Shutdown
//!
//! 학습 목표
//! 취소 신호가 이미 와 있어도 큐에 들어온 작업을 모두 drain한 뒤 종료하는 워커 풀을 구현한다.
//!
//! 요구사항
//! 1. capacity가 total_jobs.max(1)인 채널을 만들고 0..total_jobs를 모두 try_send한 뒤 Sender를 drop하시오.
//! 2. workers가 0이면 1로 간주하시오.
//! 3. CancellationToken을 만든 뒤 미리 cancel()하시오.
//! 4. 각 워커는 Arc<Mutex<Receiver>>에서 작업을 꺼내 제곱을 계산하되, 취소 신호가 와 있어도 큐에 남은 작업을 모두 처리한 뒤 종료하시오.
//! 5. 모든 워커 결과를 합쳐 오름차순으로 정렬해 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 채널에 넣은 작업을 버리지 마시오.

use std::sync::Arc;
use tokio::sync::mpsc;
use tokio_util::sync::CancellationToken;

pub async fn drain_after_cancel(total_jobs: usize, workers: usize) -> Vec<u64> {
    todo!()
}
