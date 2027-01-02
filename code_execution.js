let update_timeout = null;
let excercise_json_url = excercise_url + ".json";
let parsed_file = null;
let codebox = null;

async function post_data_iframe(){
    const response = await fetch(excercise_url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8'
        },
        body: new URLSearchParams(parsed_file.collect_data())
    });

    const html = await response.text();

    document.getElementById('output').srcdoc = html;
}

function update_buffer(wrapped_async_function) {
    if (update_timeout) {
        clearTimeout(update_timeout);
    }

    update_timeout = setTimeout(wrapped_async_function, 1000); // Delay of 1 second
}

async function start(){
    parsed_file = await fetch(excercise_json_url)
        .then(response => response.json())
        .then(data => {
            console.log("Fetched JSON data:", data);
            return ParsedFile.from_json(data);
        })
        .catch(error => {
            console.error("Error fetching JSON data:", error);
            throw error;
        });
    
    codebox = new CodeBoxHandler(document.getElementById('code-container'), parsed_file, true, false, () => update_buffer(post_data_iframe));
}

start().then(() => {
    post_data_iframe(); // Initial call to populate the output iframe
}).catch(error => {
    console.error("Error during initialization:", error);
});