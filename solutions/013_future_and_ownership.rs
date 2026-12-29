// Reference solution for Exercise 013 - Future와 소유권
pub async fn measure_and_return(text: String) -> (String, usize) {
    let len = async { text.len() }.await;
    (text, len)
}
