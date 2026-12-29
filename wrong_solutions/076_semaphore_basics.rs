// Representative WRONG solution for Exercise 076 - Semaphore
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::Semaphore;

pub async fn permit_probe() -> (bool, bool) {
    // Wrong: gives the semaphore three permits and expects the third acquire to succeed.
    let semaphore = Semaphore::new(3);
    let _first = semaphore.try_acquire().unwrap();
    let _second = semaphore.try_acquire().unwrap();
    let third_before_release = semaphore.try_acquire().is_ok();
    (third_before_release, true)
}
