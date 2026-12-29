// Reference solution for Exercise 031 - #[tokio::main] 이해
#[tokio::main]
pub async fn exercise() -> u32 {
    let handle = tokio::spawn(async { 6 * 7 });
    handle.await.expect("task panicked")
}
