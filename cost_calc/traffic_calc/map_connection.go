package traffic_calc

import (
	"encoding/json"
	"fmt"
	"net/http"
	"os"
)

const URL = "https://api.tomtom.com/routing/1/calculateRoute/%s:%s/json?key=%s&routeType=fastest&traffic=true"

// Top-level API response
type apiResponse struct {
	Routes []route `json:"routes"`
}

type route struct {
	Summary routeSummary `json:"summary"`
}

type routeSummary struct {
	LengthInMeters        int `json:"lengthInMeters"`
	TravelTimeInSeconds   int `json:"travelTimeInSeconds"`
	TrafficDelayInSeconds int `json:"trafficDelayInSeconds"`
}

// RouteResponse is the simplified result returned to callers.
type RouteResponse struct {
	LengthInMeters        int
	TravelTimeInSeconds   int
	TrafficDelayInSeconds int
}

type Location struct {
	Latitude  float64 `json:"latitude"`
	Longitude float64 `json:"longitude"`
}

func GetRoute(origin, destination Location) (RouteResponse, error) {
	apiKey := os.Getenv("TOMTOM_API_KEY")
	if apiKey == "" {
		return RouteResponse{}, fmt.Errorf("TOMTOM_API_KEY environment variable is not set")
	}

	client := &http.Client{}
	originStr := fmt.Sprintf("%f,%f", origin.Latitude, origin.Longitude)
	destStr := fmt.Sprintf("%f,%f", destination.Latitude, destination.Longitude)
	url := fmt.Sprintf(URL, originStr, destStr, apiKey)

	req, err := http.NewRequest("GET", url, nil)
	if err != nil {
		return RouteResponse{}, err
	}
	resp, err := client.Do(req)
	if err != nil {
		return RouteResponse{}, err
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return RouteResponse{}, fmt.Errorf("API returned status %d", resp.StatusCode)
	}

	var apiResp apiResponse
	err = json.NewDecoder(resp.Body).Decode(&apiResp)
	if err != nil {
		return RouteResponse{}, err
	}
	if len(apiResp.Routes) == 0 {
		return RouteResponse{}, fmt.Errorf("no routes found in API response")
	}

	summary := apiResp.Routes[0].Summary
	return RouteResponse{
		LengthInMeters:        summary.LengthInMeters,
		TravelTimeInSeconds:   summary.TravelTimeInSeconds,
		TrafficDelayInSeconds: summary.TrafficDelayInSeconds,
	}, nil
}
