// Reference solution for Exercise 038 - async move
pub fn into_future(text: String) -> impl std::future::Future<Output = String> {
    async move { text.to_uppercase() }
}
