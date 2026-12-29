// Reference solution for Exercise 023 - tokio::spawn
pub async fn spawn_double(value: u32) -> u32 {
    let handle = tokio::spawn(async move { value * 2 });
    handle.await.expect("spawned task panicked")
}
