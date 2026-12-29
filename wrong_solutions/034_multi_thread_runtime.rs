// Representative WRONG solution for Exercise 034 - multi_thread runtime
// This file exists only for grader verification; it must fail the tests.
use std::thread::ThreadId;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct RuntimeReport {
    pub worker_threads: usize,
    pub task_count: usize,
    pub task_thread: ThreadId,
    pub caller_thread: ThreadId,
}

pub fn inspect_runtime() -> RuntimeReport {
    // Wrong runtime: one worker and it is the caller thread itself.
    let caller_thread = std::thread::current().id();
    let runtime = tokio::runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .unwrap();
    let (worker_threads, task_thread) = runtime.block_on(async {
        let workers = tokio::runtime::Handle::current().metrics().num_workers();
        let handle = tokio::spawn(async { std::thread::current().id() });
        (workers, handle.await.unwrap())
    });
    RuntimeReport {
        worker_threads,
        task_count: 1,
        task_thread,
        caller_thread,
    }
}
