class TextItem {
    constructor(text, show) {
        this.text = text;
        this.show = show;
    }

    is_field() {
        return false;
    }

    static from_json(json) {
        return new this(json.text, json.show);
    }

    original_string() {
        return this.text;
    }

    collect_data(data) {
        return data;
    }
    
    /**
     * @param {Function} on_update_callable Not used.
     * @returns {HTMLElement} HTML element for the text item.
     */
    generate_html(on_update_callable, editable = false) {
        let shown_text = this.show ? this.text : "";
        let element = document.createElement('span');
        element.setAttribute('contenteditable', false);
        element.textContent = shown_text;
        return element;
    }

    get_line_count_increase(){
        return (this.text.match(/\n/g) || []).length;
    }
}

class FieldItem extends TextItem {
    constructor(text, id) {
        super(text, true);
        this.id = id;
        this.data = "";
    }

    is_field() {
        return true;
    }

    static from_json(json) {
        return new this(json.text, json.id);
    }

    original_string() {
        return this.text;
    }

    collect_data(data) {
        if(!data[this.id]) {
            data[this.id] = "";
        }
        data[this.id] += this.data;
        return data;
    }

    /**
     * @param {Function} on_update_callable Called when line numbers need to be updated (e.g., when a field is edited).
     * @returns {HTMLElement} HTML element for the field item, which is editable and updates its data on input.
     */
    generate_html(on_update_callable, editable = true) {
        let element = document.createElement('span');
        element.setAttribute('contenteditable', editable);
        element.addEventListener('input', (event) => {
            this.data = event.target.textContent;
            //Remove br elements
            const brElements = element.querySelectorAll('code span br');
            brElements.forEach(br => br.remove());
            on_update_callable();
        });
        element.textContent = this.data;
        return element;
    }

    get_line_count_increase(for_user_data = true){
        if(for_user_data){
            return (this.data.match(/\n/g) || []).length;
        }
        return (this.text.match(/\n/g) || []).length;
    }
}

class ParsedFile {
    constructor(items) {
        this.items = items;
    }

    static from_json(json) {
        if (typeof json === "string") {
            json = JSON.parse(json);
        }

        const items = json.map((item) => {
            if (item.type === "field") {
                return FieldItem.from_json(item);
            }
            return TextItem.from_json(item);
        });

        return new this(items);
    }

    original_string() {
        return this.items.map((item) => item.original_string()).join("");
    }

    collect_data() {
        return this.items.reduce((data, item) => item.collect_data(data), {});
    }

    /**
     * @param {Function} on_update_callable Called when code is updated (e.g., when a field is edited).
     * @returns {HTMLElement[]} HTML elements for each item in the parsed file.
     */
    generate_html(on_update_callable, editable = true) {
        return this.items.map((item) => item.generate_html(on_update_callable, editable));
    }

    /**
     * 
     * @param {*} only_visible 
     * @returns string of line numbers, separated by newlines. If only_visible is true, only counts lines for items that are visible.
     */
    generate_line_numbers_html(only_visible = false, for_user_data = true) {
        let lineCount = 1;
        const lineNumbers = [];

        for (const item of this.items) {
            const lineCountIncrease = item.get_line_count_increase(for_user_data);
            for (let i = 0; i < lineCountIncrease; i++) {
                if (!only_visible || item.show) {
                    lineNumbers.push(lineCount);
                }
                lineCount++;
            }
        }
        lineNumbers.push(lineCount);
        return lineNumbers.join("\n");
    }
}


class CodeBoxHandler{
    /**
     * 
     * @param {*} div_element 
     * @param {*} parsed_file 
     * @param {*} show_user_data Whether to show line numbers for user data. If false, the original data will be shown, non editable.
     * @param {*} show_invisible_fields Whether to show visible lines of code. If false, invisible lines will not be shown, but will be counted in the line numbers.
     * @param {*} on_update_callable Called when code is updated (e.g., when a field is edited).
     */
    constructor(div_element, parsed_file, show_user_data, show_invisible_fields, on_update_callable) {
        this.div_element = div_element;
        this.parsed_file = parsed_file;
        this.show_user_data = show_user_data;
        this.show_invisible_fields = show_invisible_fields;
        this.on_update_callable = on_update_callable;

        this.linenumber_element = document.createElement('code');
        this.linenumber_element.classList.add('line-numbers');
        this.code_element = document.createElement('code');
        this.code_element.classList.add('code-content');
        this.div_element.appendChild(this.linenumber_element);
        this.div_element.appendChild(this.code_element);
        this.update_code();
        this.update_line_numbers();
    }

    update_line_numbers() {
        this.linenumber_element.textContent = this.parsed_file.generate_line_numbers_html(!this.show_invisible_fields, this.show_user_data);
    }

    update_code(){
        this.code_element.innerHTML = '';
        const html_elements = this.parsed_file.generate_html(() => {this.update_line_numbers(); this.on_update_callable()}, this.show_user_data);
        for (const element of html_elements) {
            this.code_element.appendChild(element);
        }
    }

    get_user_data(){
        return this.parsed_file.collect_data();
    }
}