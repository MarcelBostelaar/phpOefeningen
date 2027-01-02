<?php

//Structure for reading json and processing data

class TextItem
{
    public $text;
    public $show;

    public function __construct($text, $show)
    {
        $this->text = $text;
        $this->show = $show;
    }

    public function is_field()
    {
        return false;
    }

    public static function from_json($json)
    {
        return new self($json['text'], $json['show']);
    }

    public function original_string()
    {
        return $this->text;
    }

    public function filled_string($items)
    {
        return $this->text;
    }
}

class FieldItem extends TextItem
{
    public $id;

    public function __construct($text, $id)
    {
        parent::__construct($text, true);
        $this->id = $id;
    }

    public function is_field()
    {
        return true;
    }

    public static function from_json($json)
    {
        return new self($json['text'], $json['id']);
    }

    public function original_string()
    {
        return $this->text;
    }

    public function filled_string($items)
    {
        $id = $this->id;
        return array_key_exists($this->id, $items) ? $items[$this->id] : throw new Exception("Field $id not found in given data");
    }
}

class ParsedFile
{
    public $items;

    public function __construct($items)
    {
        $this->items = $items;
    }

    public static function from_json($json)
    {
        if (is_string($json)) {
            $json = json_decode($json, true);
        }

        $items = array_map(function ($item) {
            if ($item['type'] === 'field') {
                return FieldItem::from_json($item);
            }
            return TextItem::from_json($item);
        }, $json);

        return new self($items);
    }

    public function original_string()
    {
        $text = '';
        foreach ($this->items as $item) {
            $text .= $item->original_string();
        }
        return $text;
    }

    public function filled_string($items)
    {
        $text = '';
        foreach ($this->items as $item) {
            $text .= $item->filled_string($items);
        }
        return $text;
    }

    public function get_all_required_ids(){
        $keys = [];
        foreach ($this->items as $item) {
            if($item->is_field()){
                $keys[$item->id] = true;
            }
        }
        return $keys;
    }

    public function filter_and_check_required_data($data){
        $required = $this->get_all_required_ids();
        foreach(array_keys($required) as $key){
            if(!array_key_exists($key, $data)){
                throw new Exception("Missing data with id: $key"); 
            }
            $required[$key] = $data[$key];
        }
        return $required;
    }
}