// Simple jQuery AJAX code for Like / Unlike and Add Comment.

// Django needs the CSRF token for every POST request.
function getCsrfToken() {
    return $("input[name=csrfmiddlewaretoken]").first().val();
}

$(document).ready(function () {

    // ---------------- LIKE / UNLIKE ----------------
    $(".like-btn").click(function () {

        var button = $(this);
        var blogId = button.data("blog-id");

        $.ajax({
            url: "/blog/like/" + blogId + "/",
            type: "POST",
            data: {
                csrfmiddlewaretoken: getCsrfToken()
            },
            success: function (response) {
                // update the button text and the like count
                if (response.liked) {
                    button.text("👍 Liked (" + response.total_likes + ")");
                } else {
                    button.text("👍 Like (" + response.total_likes + ")");
                }
            },
            error: function () {
                alert("You are not allowed to like this notice.");
            }
        });
    });

    // ---------------- ADD COMMENT ----------------
    $(".comment-form").submit(function (event) {

        event.preventDefault();   // stop the normal page reload

        var form = $(this);
        var blogId = form.data("blog-id");
        var textBox = form.find("input[name=comment]");
        var text = textBox.val();

        if (text === "") {
            return;
        }

        $.ajax({
            url: "/blog/comment/" + blogId + "/",
            type: "POST",
            data: {
                csrfmiddlewaretoken: getCsrfToken(),
                comment: text
            },
            success: function (response) {
                // add the new comment at the end of the comment list
                $("#comment-list-" + blogId).append(
                    "<p><b>" + response.username + "</b> : " +
                    response.comment +
                    " <small>(" + response.created_at + ")</small></p>"
                );
                textBox.val("");
            },
            error: function () {
                alert("You are not allowed to comment on this notice.");
            }
        });
    });

});
