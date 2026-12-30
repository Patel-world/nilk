use nilk::prelude::*;
use nilk_calendar::Event;

#[component]
pub fn App() -> Widget {
    let result = use_signal(|| "nothing yet".to_string());
    let open = move |event: Event| {
        spawn_then(nilk_calendar::open_editor(event), move |r| {
            result.set(match r {
                Ok(r) => format!("{r:?}"),
                Err(e) => e.code,
            })
        });
    };
    let day = Date::new(2027, 1, 15);
    let dentist = move || {
        Event::new("Dentist", (day, Time::new(9, 30)), (day, Time::new(10, 0)))
            .location("12 Allen Ave")
            .notes("Bring the X-ray")
    };
    #[cfg(target_os = "ios")]
    use_hook(move || open(dentist()));
    ui! {
        SafeArea(child: Padding(padding: EdgeInsets::all(24), child: Column(spacing: 16, children: [
            Text("Calendar", style: TextStyle::new().font_size(28)),
            Button(label: "Dentist", on_pressed: move |_| open(dentist())),
            Button(label: "Tokyo call", on_pressed: move |_| open(
                Event::new("Tokyo", (day, Time::new(9, 30)), (day, Time::new(10, 0))).time_zone("Asia/Tokyo"))),
            Button(label: "Trip", on_pressed: move |_| open(
                Event::all_day("Trip", Date::new(2027, 3, 1), Date::new(2027, 3, 3)))),
            Button(label: "Bad zone", on_pressed: move |_| open(
                Event::new("Bad", (day, Time::new(9, 30)), (day, Time::new(10, 0))).time_zone("Mars/Base"))),
            Text("Answer: {result}"),
        ])))
    }
}

#[cfg(target_os = "android")]
nilk_android::export_app!(App);

#[cfg(target_os = "ios")]
nilk_ios::export_app!(App);
