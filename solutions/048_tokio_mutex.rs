// Reference solution for Exercise 048 - tokio::sync::Mutex
use std::sync::Arc;
use tokio::sync::Mutex;

pub async fn tokio_mutex_increment(mutex: Arc<Mutex<u64>>, rounds: usize) -> u64 {
    let mut last = 0;
    for _ in 0..rounds {
        let mut guard = mutex.lock().await;
        *guard += 1;
        tokio::task::yield_now().await;
        *guard += 1;
        last = *guard;
    }
    last
}
