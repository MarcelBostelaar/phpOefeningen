<?php global $excercise_url;?>

<div id="code-container">
    
</div>

<iframe id="output"></iframe>
<iframe id="expected" src="<?php echo $excercise_url; ?>"></iframe>


<script src="Classes.js"></script>
<script>
    let excercise_url = "<?php echo $excercise_url; ?>";
</script>
<script src="code_execution.js"></script>
<style>
    code span[contenteditable="true"] {
        background-color: #f0f0f0;
        border: 1px solid #ccc;
    }

    code span[contenteditable="true"]::before
    , code span[contenteditable="true"]::after 
    {
        content: "\00a0"; /* Non-breaking space */
    }
    code{
        white-space: pre-wrap;
    }

    #code-container {
        display: flex;
        flex-direction: row;
        align-items: flex-start;
        flex-grow: 1;
        overflow-x: scroll;
    }
    .line-numbers {
        text-align: right;
        margin-right: 10px;
        color: #888;
        user-select: none;
    }
</style>