// Reference solution for Exercise 033 - current_thread runtime
use std::thread::ThreadId;

pub fn task_ids() -> (ThreadId, Vec<ThreadId>) {
    let caller = std::thread::current().id();
    let runtime = tokio::runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .expect("failed to build runtime");
    let ids = runtime.block_on(async {
        let mut handles = Vec::new();
        for _ in 0..3 {
            handles.push(tokio::spawn(async {
                tokio::task::yield_now().await;
                std::thread::current().id()
            }));
        }
        let mut ids = Vec::new();
        for handle in handles {
            ids.push(handle.await.expect("task panicked"));
        }
        ids
    });
    (caller, ids)
}
