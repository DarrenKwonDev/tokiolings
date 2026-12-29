// Reference solution for Exercise 012 - async block
pub async fn sum_with_block(a: i32, b: i32) -> i32 {
    let future = async { a + b };
    future.await
}
