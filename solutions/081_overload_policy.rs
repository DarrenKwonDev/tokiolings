// Reference solution for Exercise 081 - 과부하 처리 및 오류 정책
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
    let workers = workers.max(1);
    let capacity = capacity.max(1);

    let (job_tx, job_rx) = mpsc::channel::<JobSpec>(capacity);
    let shared_job_rx = Arc::new(tokio::sync::Mutex::new(job_rx));
    let (report_tx, mut report_rx) = mpsc::unbounded_channel::<JobReport>();

    let mut handles = Vec::with_capacity(workers);
    for _ in 0..workers {
        let shared_job_rx = Arc::clone(&shared_job_rx);
        let report_tx = report_tx.clone();
        handles.push(tokio::spawn(async move {
            loop {
                let job = {
                    let mut rx = shared_job_rx.lock().await;
                    rx.recv().await
                };
                let Some(job) = job else {
                    break;
                };

                let work = async {
                    sleep(Duration::from_millis(job.work_ms)).await;
                    if job.fail {
                        JobOutcome::Failed
                    } else {
                        JobOutcome::Completed(job.id as u64 * 10)
                    }
                };
                let outcome = match timeout(Duration::from_millis(limit_ms), work).await {
                    Ok(outcome) => outcome,
                    Err(_elapsed) => JobOutcome::TimedOut,
                };
                if report_tx.send(JobReport { id: job.id, outcome }).is_err() {
                    break;
                }
            }
        }));
    }
    drop(report_tx);

    let mut reports = Vec::new();
    for job in jobs {
        match job_tx.try_send(job) {
            Ok(()) => {}
            Err(mpsc::error::TrySendError::Full(job)) => reports.push(JobReport {
                id: job.id,
                outcome: JobOutcome::Rejected,
            }),
            Err(mpsc::error::TrySendError::Closed(job)) => reports.push(JobReport {
                id: job.id,
                outcome: JobOutcome::Rejected,
            }),
        }
    }
    drop(job_tx);

    for handle in handles {
        handle.await.expect("worker task panicked");
    }
    while let Ok(report) = report_rx.try_recv() {
        reports.push(report);
    }
    reports.sort_by_key(|report| report.id);
    reports
}
