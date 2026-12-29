// Representative WRONG solution for Exercise 013 - Future와 소유권
// This file exists only for grader verification; it must fail the tests.
pub async fn measure_and_return(text: String) -> (String, usize) {
    // Wrong: counts Unicode scalar values (chars) instead of bytes.
    let len = text.chars().count();
    (text, len)
}
