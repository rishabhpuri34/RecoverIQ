
from unittest.mock import patch

from django.core.cache import cache
from django.test import TestCase
from django.contrib.auth import get_user_model

from .models import Reactor, Scenario


class HomePageTests(TestCase):

    def test_homepage_loads_successfully(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_simulator_is_public(self):
        response = self.client.get("/simulator/")
        self.assertEqual(response.status_code, 200)

    def test_scenario_history_requires_login(self):
        response = self.client.get("/scenarios/")
        self.assertEqual(response.status_code, 302)


class ScenarioPrivacyTests(TestCase):

    def test_users_cannot_see_other_users_scenarios(self):
        User = get_user_model()

        user_a = User.objects.create_user(
            username="user_a",
            password="TestPassword123!"
        )

        user_b = User.objects.create_user(
            username="user_b",
            password="TestPassword123!"
        )

        reactor = Reactor.objects.create(
            name="Test Reactor",
            facility="Test Facility"
        )

        Scenario.objects.create(
            user=user_a,
            reactor=reactor,
            name="Private Scenario A",
            mgcl2_flow_lpm=0.4,
            naoh_flow_lpm=0.3,
            recycle_flow_lpm=100,
            feed_op_mg_l=110,
            temperature_c=16,
            predicted_conversion=0.45
        )

        self.client.force_login(user_b)

        response = self.client.get("/scenarios/")

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Private Scenario A")


class ScenarioPredictionTests(TestCase):

    def setUp(self):
        self.reactor = Reactor.objects.create(
            name="Test Reactor",
            facility="Test Facility"
        )

        self.user = get_user_model().objects.create_user(
            username="test_operator",
            password="TestPassword123!"
        )

        self.scenario_data = {
            "reactor": self.reactor.id,
            "name": "Higher Magnesium Test",
            "mgcl2_flow_lpm": 0.42,
            "naoh_flow_lpm": 0.45,
            "recycle_flow_lpm": 100,
            "feed_op_mg_l": 110,
            "temperature_c": 16,
        }

        # Mock private model dependencies.
        baseline_patcher = patch(
            "core.views.get_baseline_feed_tp",
            return_value=10.0
        )

        ranges_patcher = patch(
            "core.views.check_training_ranges",
            return_value=[]
        )

        prediction_patcher = patch(
            "core.views.predict_conversion"
        )

        self.mock_baseline = baseline_patcher.start()
        self.mock_ranges = ranges_patcher.start()
        self.mock_predict = prediction_patcher.start()

        self.addCleanup(baseline_patcher.stop)
        self.addCleanup(ranges_patcher.stop)
        self.addCleanup(prediction_patcher.stop)

        self.mock_predict.side_effect = [0.45, 0.40]

    def test_authenticated_prediction_is_saved(self):
        self.client.force_login(self.user)

        response = self.client.post(
            "/simulator/",
            self.scenario_data
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Scenario.objects.count(), 1)

        scenario = Scenario.objects.get()

        self.assertEqual(scenario.user, self.user)
        self.assertEqual(scenario.reactor, self.reactor)

        self.assertAlmostEqual(
            scenario.predicted_conversion, 0.45
        )

        self.assertAlmostEqual(
            scenario.baseline_conversion, 0.40
        )

        self.assertEqual(self.mock_predict.call_count, 2)

    def test_guest_prediction_is_displayed(self):
        response = self.client.post(
            "/simulator/",
            self.scenario_data
        )

        self.assertEqual(response.status_code, 200)

        result = response.context["guest_result"]

        self.assertAlmostEqual(
            result["predicted_percent"], 45.0
        )

        self.assertAlmostEqual(
            result["baseline_percent"], 40.0
        )

        self.assertEqual(result["difference"], "+5.00")
        self.assertEqual(self.mock_predict.call_count, 2)

    def test_guest_prediction_is_not_saved(self):
        response = self.client.post(
            "/simulator/",
            self.scenario_data
        )

        self.assertEqual(response.status_code, 200)
        self.assertIsNotNone(response.context["guest_result"])
        self.assertEqual(Scenario.objects.count(), 0)

    def test_out_of_range_inputs_are_rejected(self):
        self.scenario_data["mgcl2_flow_lpm"] = 2.0

        self.mock_ranges.return_value = [
            "Outside historical training range"
        ]

        response = self.client.post(
            "/simulator/",
            self.scenario_data
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(Scenario.objects.count(), 0)

        self.mock_predict.assert_not_called()

    def test_invalid_model_output_is_rejected(self):
        self.mock_predict.side_effect = [1.20, 0.40]

        response = self.client.post(
            "/simulator/",
            self.scenario_data
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(Scenario.objects.count(), 0)

        self.assertContains(
            response,
            "The model produced an invalid conversion."
        )
