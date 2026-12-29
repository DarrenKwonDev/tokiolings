// Reference solution for Exercise 034 - multi_thread runtime
use std::thread::ThreadId;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct RuntimeReport {
    pub worker_threads: usize,
    pub task_count: usize,
    pub task_thread: ThreadId,
    pub caller_thread: ThreadId,
}

pub fn inspect_runtime() -> RuntimeReport {
    let caller_thread = std::thread::current().id();
    let runtime = tokio::runtime::Builder::new_multi_thread()
        .worker_threads(3)
        .enable_all()
        .build()
        .expect("failed to build multi_thread runtime");
    let (worker_threads, task_thread) = runtime.block_on(async {
        let workers = tokio::runtime::Handle::current().metrics().num_workers();
        let handle = tokio::spawn(async { std::thread::current().id() });
        let task_thread = handle.await.expect("task panicked");
        (workers, task_thread)
    });
    RuntimeReport {
        worker_threads,
        task_count: 1,
        task_thread,
        caller_thread,
    }
}
