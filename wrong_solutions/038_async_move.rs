// Representative WRONG solution for Exercise 038 - async move
// This file exists only for grader verification; it must fail the tests.
pub fn into_future(text: String) -> impl std::future::Future<Output = String> {
    // Wrong: borrows `text`, so the returned future is not 'static and cannot be spawned.
    async { text.to_uppercase() }
}
