package com.ur.urcap.examples.imagereceiver.impl;

import com.ur.urcap.api.contribution.ProgramNodeContribution;
import com.ur.urcap.api.contribution.ProgramNodeService;
import com.ur.urcap.api.domain.URCapAPI;
import com.ur.urcap.api.domain.data.DataModel;

import java.io.InputStream;

public class ImageReceiverProgramNodeService implements ProgramNodeService {

	@Override
	public String getId() {
		return "ImageReceiverNode";
	}

	@Override
	public String getTitle() {
		return "Image Receiver";
	}

	@Override
	public InputStream getHTML() {
		return this.getClass().getResourceAsStream(
			"/com/ur/urcap/examples/imagereceiver/impl/programnode.html");
	}

	@Override
	public boolean isDeprecated() {
		return false;
	}

	@Override
	public boolean isChildrenAllowed() {
		return false;
	}

	@Override
	public ProgramNodeContribution createNode(URCapAPI api, DataModel model) {
		return new ImageReceiverProgramNodeContribution(api, model);
	}
}
