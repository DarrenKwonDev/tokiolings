mod cli;
mod content;
mod model;
mod runner;
mod state;
mod sync;
mod tui;
mod ui;
mod verify;

fn main() {
    let code = cli::run();
    std::process::exit(code);
}
