"""The api leaves out the franchise grouping of anime, which has web pages only."""

from http import HTTPStatus

from api.tests.base import YamtrackApiTestCase
from app.models import AnimeSeries, Item, MediaTypes, Sources, Status
from lists.models import CustomList, CustomListItem


class AnimeSeriesTests(YamtrackApiTestCase):
    """A user with a tracked anime series, which is also on one of their lists."""

    def setUp(self):
        """Track a series and put it on a list."""
        super().setUp()
        item = Item.objects.create(
            media_id="series-1",
            source=Sources.MAL.value,
            media_type=MediaTypes.ANIME_SERIES.value,
            title="A Franchise",
            image="http://example.com/image.jpg",
        )
        AnimeSeries.objects.create(
            item=item,
            user=self.user1,
            status=Status.PLANNING.value,
        )
        self.custom_list = CustomList.objects.create(name="List", owner=self.user1)
        CustomListItem.objects.create(custom_list=self.custom_list, item=item)

    def test_endpoints_that_gather_every_type_still_answer(self):
        """A series must not break the endpoints that collect all media."""
        base = f"/api/v1/lists/{self.custom_list.id}"
        for url in ("/api/v1/media/", f"{base}/", f"{base}/items/"):
            with self.subTest(url=url):
                response = self.client.get(url, **self.auth_headers)

                self.assertEqual(response.status_code, HTTPStatus.OK)
                self.assertNotIn("A Franchise", response.content.decode())

    def test_series_type_is_not_offered(self):
        """Its own routes reject the type instead of failing."""
        response = self.client.get("/api/v1/media/animeseries/", **self.auth_headers)

        self.assertEqual(response.status_code, HTTPStatus.BAD_REQUEST)
