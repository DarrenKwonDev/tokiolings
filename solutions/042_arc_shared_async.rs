// Reference solution for Exercise 042 - Arc를 이용한 공유
use std::sync::Arc;
use tokio::sync::Barrier;

pub async fn arc_parallel_sums(values: Vec<u64>) -> (u64, usize) {
    let data = Arc::new(values);
    let barrier = Arc::new(Barrier::new(3));

    let even_data = Arc::clone(&data);
    let even_barrier = Arc::clone(&barrier);
    let even_task = tokio::spawn(async move {
        even_barrier.wait().await;
        even_data.iter().step_by(2).sum::<u64>()
    });

    let odd_data = Arc::clone(&data);
    let odd_barrier = Arc::clone(&barrier);
    let odd_task = tokio::spawn(async move {
        odd_barrier.wait().await;
        odd_data.iter().skip(1).step_by(2).sum::<u64>()
    });

    // Both tasks hold an Arc clone, and main holds the original: 3 owners.
    let owners = Arc::strong_count(&data);
    barrier.wait().await;
    let even = even_task.await.expect("even task panicked");
    let odd = odd_task.await.expect("odd task panicked");
    (even + odd, owners)
}
