// Reference solution for Exercise 076 - Semaphore
use tokio::sync::Semaphore;

pub async fn permit_probe() -> (bool, bool) {
    let semaphore = Semaphore::new(2);
    let first = semaphore.try_acquire().expect("first permit");
    let _second = semaphore.try_acquire().expect("second permit");
    let third_before_release = semaphore.try_acquire().is_ok();
    drop(first);
    let after_release = semaphore.try_acquire().is_ok();
    (third_before_release, after_release)
}
