// Representative WRONG solution for Exercise 042 - Arc를 이용한 공유
// This file exists only for grader verification; it must fail the tests.
use std::sync::Arc;
use tokio::sync::Barrier;

pub async fn arc_parallel_sums(values: Vec<u64>) -> (u64, usize) {
    // Wrong: clones the Vec into each task and reports a single Arc owner.
    let barrier = Arc::new(Barrier::new(3));
    let even_values = values.clone();
    let b1 = Arc::clone(&barrier);
    let even_task = tokio::spawn(async move {
        b1.wait().await;
        even_values.iter().step_by(2).sum::<u64>()
    });
    let odd_values = values.clone();
    let b2 = Arc::clone(&barrier);
    let odd_task = tokio::spawn(async move {
        b2.wait().await;
        odd_values.iter().skip(1).step_by(2).sum::<u64>()
    });
    let owners = 1;
    barrier.wait().await;
    let even = even_task.await.unwrap();
    let odd = odd_task.await.unwrap();
    (even + odd, owners)
}
