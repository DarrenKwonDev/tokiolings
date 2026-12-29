// Reference solution for Exercise 079 - Notify
use tokio::sync::Notify;
use tokio::time::{timeout, Duration};

pub async fn notify_before_wait() -> bool {
    let notify = Notify::new();
    // No waiter yet: notify_one stores one permit.
    notify.notify_one();
    let waiter = async {
        notify.notified().await;
        true
    };
    timeout(Duration::from_millis(10), waiter).await.unwrap_or(false)
}
