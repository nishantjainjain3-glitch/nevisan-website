import csv

rows = [
    # Directory, Tier, URL, Category, DR, Dofollow, Submission Date, Status, Live URL, Backlink Verified, Positioning Variant Used, Tags Used, Account Email, Notes
    ["IndiaMART", "Local B2B", "https://www.indiamart.com/company/50497338/nevisan.html", "Business listing", "", "Unknown", "2026-12-29", "Live", "https://www.indiamart.com/company/50497338/nevisan.html", "No", "Profile", "", "", "Profile live under D.J. Trading. Company description fixed 2026-12-29 (PCOS claim removed, 499 framing, FSSAI numbers, research link). Product prices left at 200/pack by owner decision."],
    ["JustDial", "Local Business", "https://www.justdial.com/Guwahati/Nevisan-Tea-Opposite-Astc-Bus-Stand-Paltan-Bazaar/9999PX361-X361-261013173600-U9X4_BZDET", "Business listing", "", "Unknown", "", "Live", "https://www.justdial.com/Guwahati/Nevisan-Tea-Opposite-Astc-Bus-Stand-Paltan-Bazaar/9999PX361-X361-261013173600-U9X4_BZDET", "No", "Local", "", "", "Several category listings live. Verify address/phone and website link."],
    ["Hotfrog India", "Local Business", "https://www.hotfrog.in/", "Business listing", "", "Unknown", "", "Live", "https://www.hotfrog.in/search/India/nevisan", "No", "Local", "", "care@nevisan.in already registered", "Already listed and Verified as Nevisan Tea, Paltan Bazar, Guwahati. Nothing to do."],
    ["LinkedIn Company", "Profile", "https://www.linkedin.com/company/nevisantea/", "Profile", "", "Nofollow", "", "Live", "https://www.linkedin.com/company/nevisantea/", "No", "Profile", "", "", "Profile links nevisan.in. Nofollow but drives referral traffic and brand entity."],
    ["Instagram", "Profile", "https://www.instagram.com/nevisan.tea/", "Profile", "", "Nofollow", "", "Live", "https://www.instagram.com/nevisan.tea/", "No", "Profile", "", "", "Profile bio links nevisan.in. Nofollow."],
    ["YouTube", "Profile", "https://www.youtube.com/@nevisantea", "Profile", "", "Nofollow", "", "Live", "https://www.youtube.com/@nevisantea", "No", "Profile", "", "", "Brand intro video links nevisan.in with UTM."],
    ["Facebook", "Profile", "https://www.facebook.com/nevisantea", "Profile", "", "Nofollow", "", "Live", "https://www.facebook.com/nevisantea", "No", "Profile", "", "", "Page live, posts link nevisan.in."],
    ["GitHub", "Profile", "https://github.com/nishantjainjain3-glitch/nevisan-website", "Profile", "", "Nofollow", "2026-12-29", "Live", "https://github.com/nishantjainjain3-glitch/nevisan-website", "No", "Profile", "tea, assam-tea, green-tea, ecommerce, static-website", "", "Homepage set to https://nevisan.in, topics added, README links live site."],
    ["Reddit r/IMadeThis", "Community", "https://reddit.com/r/IMadeThis/comments/1truzea/i_launched_an_organic_singleorigin_tea_brand_from", "Community post", "", "Nofollow", "", "Live", "https://reddit.com/r/IMadeThis/comments/1truzea/i_launched_an_organic_singleorigin_tea_brand_from", "No", "Community", "", "", "Launch post live, links nevisan.in."],
    ["Reddit r/herbalism", "Community", "https://reddit.com/r/herbalism/", "Community mention", "", "Nofollow", "", "Live", "https://reddit.com/r/herbalism/", "No", "Community", "", "", "Genuine mentions in threads. Keep 90/10 helpful ratio."],
    ["Substack", "Profile & Content", "https://nevisantea.substack.com/", "Newsletter", "", "Yes", "2026-12-29", "Live", "https://nevisantea.substack.com/p/nevisan-launches-ingredient-research", "Yes", "Profile", "", "", "First issue published 2026-12-29: research library launch. Links nevisan.in/research/."],
    ["PRLog", "Press Release", "https://www.prlog.org/", "Press release", "", "Yes", "2026-12-30", "Live", "https://biz.prlog.org/nevisan-tea/", "Yes", "Press", "", "care@nevisan.in", "Business profile live 2026-12-30 with dofollow links to nevisan.in and nevisan.in/research/. Press release step blocked by phone SMS code."],
    ["OpenPR", "Press Release", "https://www.openpr.com/news/submit.html", "Press release", "", "Unknown", "2026-12-30", "Draft", "", "", "Press", "", "", "Form pre-filled (Food & Beverage, 2000+ char release, nevisan research). OpenPR reCAPTCHA exceeded free quota: user needs to hit Preview then Send manually."],
    ["Best-tea roundup outreach", "Listicle Outreach", "", "Editorial backlink", "", "Yes", "2026-12-30", "Sent", "", "", "Outreach", "", "", "Emails sent to 10 verified contacts (About Time, Dilwar Creative Hub, Best Tea Bags, Valley of Tea, IndiaIdeal, Kitaya, etc). Awaiting replies."],
    ["Sulekha", "Local Business", "https://www.sulekha.com/", "Business listing", "", "Unknown", "", "Draft", "", "", "Local", "", "", "Needs account signup. Check first if a previous D.J. Trading listing exists."],
    ["SlideShare", "Profile & Content", "https://www.slideshare.net/upload", "Content upload", "", "Yes", "", "Draft", "", "", "Profile", "", "", "Upload ingredient research summary deck. Needs account."],
    ["Quora", "Community", "https://www.quora.com/", "Q&A", "", "Nofollow", "", "Draft", "", "", "Community", "", "", "Answer tea questions helpfully; link research pages where genuinely relevant."],
    ["Crunchbase", "Profile", "https://www.crunchbase.com/", "Company profile", "", "Nofollow", "", "Draft", "", "", "Profile", "", "", "Create Mahabir Enterprise / Nevisan company profile."],
    ["Pinterest", "Profile", "https://www.pinterest.com/", "Profile", "", "Nofollow", "", "Draft", "", "", "Profile", "", "", "Tea aesthetic boards linking product and journal pages."],
    ["Scoop.it", "Bookmarking", "https://www.scoop.it/", "Bookmark", "", "Unknown", "", "Draft", "", "", "Profile", "", "", "Curate research library page."],
    ["Diigo", "Bookmarking", "https://www.diigo.com/", "Bookmark", "", "Unknown", "", "Draft", "", "", "Profile", "", "", "Bookmark research library page."],
]

with open("backlink-tracker.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Directory", "Tier", "URL", "Category", "DR", "Dofollow", "Submission Date", "Status", "Live URL", "Backlink Verified", "Positioning Variant Used", "Tags Used", "Account Email", "Notes"])
    w.writerows(rows)

print("wrote", len(rows), "rows")
