// Reference solution for Exercise 037 - async block의 캡처
pub async fn append_via_block(buf: &mut Vec<i32>, value: i32) -> usize {
    let future = async {
        buf.push(value);
        buf.len()
    };
    future.await
}
