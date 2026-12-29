// Reference solution for Exercise 025 - 태스크 반환값
pub async fn spawned_upper(text: String) -> String {
    let handle = tokio::spawn(async move { text.to_uppercase() });
    handle.await.expect("uppercase task panicked")
}
