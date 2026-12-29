// Representative WRONG solution for Exercise 033 - current_thread runtime
// This file exists only for grader verification; it must fail the tests.
use std::thread::ThreadId;

pub fn task_ids() -> (ThreadId, Vec<ThreadId>) {
    // Wrong runtime kind: worker threads are distinct from the caller thread.
    let caller = std::thread::current().id();
    let runtime = tokio::runtime::Builder::new_multi_thread()
        .worker_threads(2)
        .enable_all()
        .build()
        .unwrap();
    let ids = runtime.block_on(async {
        let mut ids = Vec::new();
        for _ in 0..3 {
            ids.push(tokio::spawn(async { std::thread::current().id() }).await.unwrap());
        }
        ids
    });
    (caller, ids)
}
