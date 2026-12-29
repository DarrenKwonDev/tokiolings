// Representative WRONG solution for Exercise 079 - Notify
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::Notify;
use tokio::time::{timeout, Duration};

pub async fn notify_before_wait() -> bool {
    // Wrong: notify_waiters does not store a permit when nobody is waiting.
    let notify = Notify::new();
    notify.notify_waiters();
    let waiter = async {
        notify.notified().await;
        true
    };
    timeout(Duration::from_millis(10), waiter).await.unwrap_or(false)
}
