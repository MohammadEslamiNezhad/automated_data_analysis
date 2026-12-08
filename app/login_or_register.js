function swap_page(web_page) {
    window.open(web_page, '_self');

}
document.getElementById('login-page').addEventListener('click', function() {
    swap_page('login_page.html');
});

document.getElementById('register-page').addEventListener('click', function() {
    swap_page('register_page.html');
});