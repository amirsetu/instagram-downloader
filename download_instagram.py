import instaloader
import getpass
import time

def download_instagram(username):
    L = instaloader.Instaloader(
        download_videos=True,
        download_video_thumbnails=False,
        download_geotags=False,
        download_comments=False,
        save_metadata=False,
        compress_json=False,
        post_metadata_txt_pattern="",
    )

    password = getpass.getpass(f"Password for {username}: ")

    try:
        L.login(username, password)
        print(f"Logged in as {username}")
    except instaloader.exceptions.BadCredentialsException:
        print("Wrong username or password.")
        return
    except instaloader.exceptions.TwoFactorAuthRequiredException:
        code = input("Enter 2FA code: ")
        L.two_factor_login(code)

    profile = instaloader.Profile.from_username(L.context, username)

    print(f"\nDownloading posts for @{username}...")
    for post in profile.get_posts():
        L.download_post(post, target=f"@{username}")
        print(f"  Downloaded: {post.shortcode} ({post.date})")
        time.sleep(1)  # avoid rate limiting

    print("\nDownloading stories...")
    try:
        L.download_stories(userids=[profile.userid], filename_target=f"@{username}_stories")
        print("  Stories downloaded.")
    except Exception as e:
        print(f"  Could not download stories: {e}")

    print("\nDone! Files saved to ./@" + username)


if __name__ == "__main__":
    username = input("Enter your Instagram username: ")
    download_instagram(username)
