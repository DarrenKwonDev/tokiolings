//! Exercise 087 - 과부하 처리 및 오류 정책
//!
//! 학습 목표
//! bounded queue가 가득 차면 즉시 Rejected로 거부하고, 작업 타임아웃(TimedOut)과 실패(Failed)를 구분하는 과부하 정책을 구현한다.
//!
//! 요구사항
//! 1. workers와 capacity가 0이면 1로 간주하시오.
//! 2. 워커는 Arc<tokio::sync::Mutex<Receiver>>에서 JobSpec을 받아 작업 시간 work_ms를 timeout(limit_ms)로 감싸 실행하시오.
//! 3. work_ms가 limit_ms를 초과하면 TimedOut, 제한 안에 끝나고 fail이면 Failed, 아니면 Completed(id as u64 * 10)을 결과로 보내시오.
//! 4. main은 job_tx.try_send로 제출하되 Full이면 그 JobSpec의 id로 Rejected 보고서를 만드시오.
//! 5. 모든 보고서를 id 오름차순으로 정렬해 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 JobSpec/JobOutcome/JobReport 타입을 변경하지 마시오.
//! - 제출 단계에서 send().await로 무한 대기하지 마시오.

use std::sync::Arc;
use tokio::sync::mpsc;
use tokio::time::{sleep, timeout, Duration};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct JobSpec {
    pub id: usize,
    pub work_ms: u64,
    pub fail: bool,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum JobOutcome {
    Completed(u64),
    TimedOut,
    Failed,
    Rejected,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct JobReport {
    pub id: usize,
    pub outcome: JobOutcome,
}

pub async fn submit_jobs(
    jobs: Vec<JobSpec>,
    workers: usize,
    capacity: usize,
    limit_ms: u64,
) -> Vec<JobReport> {
    todo!()
}
