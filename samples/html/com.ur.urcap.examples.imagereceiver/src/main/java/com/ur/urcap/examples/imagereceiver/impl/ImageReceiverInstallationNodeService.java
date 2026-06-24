package com.ur.urcap.examples.imagereceiver.impl;

import com.ur.urcap.api.contribution.InstallationNodeContribution;
import com.ur.urcap.api.contribution.InstallationNodeService;
import com.ur.urcap.api.domain.URCapAPI;
import com.ur.urcap.api.domain.data.DataModel;

import java.io.InputStream;

public class ImageReceiverInstallationNodeService implements InstallationNodeService {

	@Override
	public InstallationNodeContribution createInstallationNode(URCapAPI api, DataModel model) {
		return new ImageReceiverInstallationNodeContribution(model);
	}

	@Override
	public String getTitle() {
		return "Image Receiver";
	}

	@Override
	public InputStream getHTML() {
		return this.getClass().getResourceAsStream(
			"/com/ur/urcap/examples/imagereceiver/impl/installation.html");
	}
}
