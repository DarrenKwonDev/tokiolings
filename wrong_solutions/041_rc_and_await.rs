// Representative WRONG solution for Exercise 041 - Rc와 await
// This file exists only for grader verification; it must fail the tests.
use std::rc::Rc;

pub async fn local_rc_sum(values: Vec<u64>) -> u64 {
    // Wrong: Rc is !Send, so tokio::spawn rejects this future at compile time.
    let shared = Rc::new(values);
    tokio::spawn(async move { shared.iter().sum::<u64>() })
        .await
        .unwrap()
}
