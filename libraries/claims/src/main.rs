fn main() -> std::process::ExitCode {
    if let Err(message) = sema_claims::cli::run(std::env::args().skip(1).collect()) {
        eprintln!("sema-claims: {message}");
        std::process::ExitCode::FAILURE
    } else {
        std::process::ExitCode::SUCCESS
    }
}
